#!/usr/bin/env python3
"""Sorteia, chama em paralelo e registra as cadeiras de um conselho de modelos.

  python3 cadeiras.py detectar
  python3 cadeiras.py iniciar --pasta conselho/2026-01-31-tema [--economico]
  python3 cadeiras.py rodada  --pasta conselho/2026-01-31-tema --n 1
  python3 cadeiras.py montar  --pasta conselho/2026-01-31-tema --n 1 --letra A
  python3 cadeiras.py resumo  --pasta conselho/2026-01-31-tema

Cada cadeira abre numa pasta temporária que só tem os arquivos da rodada, em
modo de leitura. O texto volta pela saída da CLI e é gravado aqui.

Só usa a biblioteca padrão do Python 3.9 ou mais novo.
"""

import argparse
import hashlib
import json
import random
import re
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

CLIS = {"claude": "claude", "codex": "codex", "antigravity": "agy"}
MODELOS = {
    "claude": "claude-opus-5-6",
    "codex": "gpt-6.3-astra",
    "antigravity": "gemini-4-neon",
}
IMAGENS = {".png", ".jpg", ".jpeg", ".webp", ".gif"}
LEITURA = "Read,Glob,Grep,WebSearch,WebFetch"
DESPACHOS = Path(__file__).resolve().parent.parent / "references" / "despachos.md"


def erro(texto, codigo=2):
    print(f"erro: {texto}", file=sys.stderr)
    raise SystemExit(codigo)


def sha(caminho):
    return hashlib.sha256(caminho.read_bytes()).hexdigest()


def congelar(pasta):
    """Hash do dossiê e de cada arquivo de material/."""
    arquivos = [pasta / "dossie.md"]
    arquivos += sorted(p for p in (pasta / "material").rglob("*") if p.is_file())
    return {a.relative_to(pasta).as_posix(): sha(a) for a in arquivos}


def abrir(pasta):
    arquivo = pasta / "conselho.json"
    if not arquivo.is_file():
        erro(f"{arquivo} não existe. Rode `iniciar` primeiro.")
    return json.loads(arquivo.read_text(encoding="utf-8"))


def gravar(pasta, estado):
    texto = json.dumps(estado, ensure_ascii=False, indent=2) + "\n"
    (pasta / "conselho.json").write_text(texto, encoding="utf-8")


def conferir_congelado(pasta, estado):
    if congelar(pasta) != estado["congelado"]:
        erro("o dossiê ou o material mudou depois do sorteio. Desfaça a mudança ou "
             "abra outra pasta de conselho, com pareceres novos.")


def detectar():
    achadas = 0
    for nome, comando in CLIS.items():
        exe = shutil.which(comando)
        if not exe:
            print(f"{nome:<12} não instalado (comando `{comando}`)")
            continue
        achadas += 1
        try:
            r = subprocess.run([exe, "--version"], capture_output=True, text=True, encoding="utf-8",
                               errors="replace", timeout=30, stdin=subprocess.DEVNULL)
            versao = (r.stdout or r.stderr).strip().splitlines()
            print(f"{nome:<12} {versao[0] if versao else 'versão não informada'} · padrão: {MODELOS[nome]}")
        except (OSError, subprocess.TimeoutExpired):
            print(f"{nome:<12} instalado, mas não respondeu a --version")
    return 0 if achadas == len(CLIS) else 1


def iniciar(a, pasta):
    if not (pasta / "dossie.md").is_file():
        erro(f"grave {pasta / 'dossie.md'} antes de sortear.")
    if (pasta / "conselho.json").exists():
        erro("este conselho já foi sorteado. Pergunta ou dossiê novo pede outra pasta.")
    modelos = dict(MODELOS)
    for item in a.cadeira:
        nome, _, modelo = item.partition("=")
        if not nome or not modelo:
            erro(f"use --cadeira nome=modelo (recebi {item!r})")
        modelos[nome] = modelo
    for nome in a.sem:
        if modelos.pop(nome, None) is None:
            erro(f"--sem {nome}: não há cadeira com esse nome")
    if not 2 <= len(modelos) <= 3:
        erro(f"o conselho tem três cadeiras, ou duas por exceção; aqui há {len(modelos)}. "
             "Use --sem para tirar uma.")
    por_fora = [n for n in modelos if a.por_fora or n not in CLIS]
    faltam = [n for n in modelos if n not in por_fora and not shutil.which(CLIS[n])]
    if faltam:
        erro(f"CLI não instalada: {', '.join(faltam)}. Combine com o usuário a troca "
             "(--cadeira), a falta (--sem) ou outro acesso ao modelo (--por-fora).")
    ler = [str(Path(p).expanduser().resolve()) for p in a.ler]
    for p in ler:
        if not Path(p).is_dir():
            erro(f"--ler espera uma pasta: {p}")
    ordem = list(modelos)
    random.SystemRandom().shuffle(ordem)
    estado = {
        "modo": "economico" if a.economico else "completo",
        "cadeiras": {letra: {"cadeira": n, "modelo": modelos[n], "por_fora": n in por_fora}
                     for letra, n in zip("ABC", ordem)},
        "vagas": [], "ler": ler, "congelado": congelar(pasta), "chamadas": [],
    }
    gravar(pasta, estado)
    for letra, c in estado["cadeiras"].items():
        print(f"{letra} = {c['cadeira']} · {c['modelo']}")
    print(f"dossiê sha256 {estado['congelado']['dossie.md']}")
    return 0


def arquivos_da_rodada(pasta, estado, n, letra):
    """Caminhos relativos que a cadeira pode ler nesta rodada."""
    vivas = [x for x in estado["cadeiras"] if x not in estado["vagas"]]
    if n == 1:
        lista = ["dossie.md"]
    elif n == 2:
        lista = ["dossie.md"] + [f"rodada-1/{x}.md" for x in vivas]
    elif n == 3:
        lista = ["dossie.md"] + [f"rodada-2/{x}.md" for x in vivas] + ["minuta.md"]
    else:
        lista = ["minuta.md", f"rodada-3/{letra}.md"]
    for item in lista:
        if not (pasta / item).is_file():
            erro(f"falta {item}. Repita a rodada anterior ou, na segunda falha da "
                 "mesma cadeira, declare --vaga LETRA.")
    return lista


def bloco(titulo):
    texto = DESPACHOS.read_text(encoding="utf-8")
    m = re.search(rf"^## {re.escape(titulo)}\n+```\n(.*?)\n```", texto, re.M | re.S)
    if not m:
        erro(f"bloco {titulo!r} não encontrado em {DESPACHOS}")
    return m.group(1)


def montar(n, letra, lista, entrega, prefixo=""):
    texto = bloco("Regras") + "\n\n" + bloco(f"Rodada {n}") + "\n"
    texto = texto.replace("<entrega>", entrega).replace("<letra>", letra)
    return texto.replace("<arquivos>", ", ".join(prefixo + x for x in lista))


def secoes_pedidas(n):
    """Seções obrigatórias: as do bloco, menos as que só valem para um tipo de voto."""
    return re.findall(r"^  \*\*(.+?)\*\* — (?!só para)", bloco(f"Rodada {n}"), re.M)


def achar_secao(texto, nome):
    return re.search(rf"^[\W_]*{re.escape(nome)}\b", texto, re.M | re.I)


def posicao(texto):
    m = achar_secao(texto, "Posição")
    resto = texto[m.end():].lstrip(" *_:#—–-\n") if m else ""
    return " ".join(resto.split("\n\n")[0].split())[:400]


def comando(cadeira, modelo, esforco, pasta, resposta, pedido, imagens, ler):
    """Devolve (argumentos, entrada padrão) de cada CLI, sempre em modo de leitura."""
    exe = shutil.which(CLIS[cadeira]) or CLIS[cadeira]
    extras = [f"--add-dir={p}" for p in ler]
    if cadeira == "claude":
        return [exe, "-p", "--safe-mode", "--no-session-persistence",
                "--permission-mode", "dontAsk", "--tools", LEITURA, "--allowedTools", LEITURA,
                "--model", modelo, "--effort", esforco, *extras], pedido
    if cadeira == "codex":
        # O sandbox read-only já lê o disco inteiro; --add-dir aqui daria escrita.
        return [exe, "exec", "--skip-git-repo-check", "--ephemeral", "--ignore-user-config",
                "--no-read-memories", "--sandbox", "read-only", "--web-search", "live",
                "--cd", str(pasta), "--output-last-message", str(resposta),
                "--model", modelo, "--effort", esforco,
                *[f"--image={i}" for i in imagens], "-"], pedido
    # --disable-slash-commands anularia o --mode plan, que é o que impede a escrita.
    return [exe, "--mode", "plan", "--sandbox", "--model", modelo, "--effort", esforco,
            *extras, "--print", pedido], None


def chamar(pasta, estado, n, letra, esforco, limite):
    """Roda uma cadeira. Devolve (texto, motivo da falha ou None, segundos)."""
    c = estado["cadeiras"][letra]
    lista = arquivos_da_rodada(pasta, estado, n, letra)
    inicio = time.monotonic()
    with tempfile.TemporaryDirectory(prefix="cadeira-") as tmp:
        base = Path(tmp).resolve()
        mesa = base / "conselho"
        for item in lista:
            (mesa / item).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(pasta / item, mesa / item)
        if (pasta / "material").is_dir():
            shutil.copytree(pasta / "material", mesa / "material")
        imagens = [p for p in sorted(mesa.rglob("*")) if p.suffix.lower() in IMAGENS]
        pedido = montar(n, letra, lista, (
            "Os arquivos estão na pasta atual. Pronto: a sua resposta é o texto completo, em Markdown, "
            "com todas as seções pedidas e nada além delas. Não responda com plano, resumo nem pedido "
            "de aprovação: o que você devolver é gravado como está."))
        resposta, saida, falhas = base / "resposta.md", base / "saida.txt", base / "erros.txt"
        args, entrada = comando(c["cadeira"], c["modelo"], esforco, mesa, resposta, pedido,
                                imagens, estado["ler"])
        extra = {"stdin": subprocess.DEVNULL}
        if entrada is not None:
            (base / "pedido.txt").write_text(entrada, encoding="utf-8")
            extra = {"stdin": (base / "pedido.txt").open("rb")}
        motivo = None
        try:
            with saida.open("wb") as o, falhas.open("wb") as e:
                codigo = subprocess.run(args, cwd=mesa, stdout=o, stderr=e,
                                        timeout=limite * 60, **extra).returncode
            if codigo:
                motivo = f"a CLI saiu com código {codigo}"
        except subprocess.TimeoutExpired:
            motivo = f"passou de {limite} min"
        except OSError as falha:
            motivo = str(falha)
        finally:
            if entrada is not None:
                extra["stdin"].close()
        ler = lambda p: p.read_text(encoding="utf-8", errors="replace") if p.exists() else ""
        texto = ler(resposta) or ler(saida)
        # Link para a pasta temporária morre junto com ela: fica só o caminho relativo.
        for raiz in (mesa.as_uri() + "/", mesa.as_posix() + "/"):
            texto = texto.replace(raiz, "")
        texto = texto.strip()
        if motivo:
            motivo += "\n" + (ler(falhas) or texto or "sem mensagem").strip()[-1200:]
        else:
            faltam = [s for s in secoes_pedidas(n) if not achar_secao(texto, s)]
            if faltam:
                motivo = "resposta sem as seções: " + ", ".join(faltam)
    return texto, motivo, round(time.monotonic() - inicio)


def rodada(a, pasta):
    estado = abrir(pasta)
    conferir_congelado(pasta, estado)
    for letra in a.vaga:
        if letra not in estado["cadeiras"]:
            erro(f"--vaga {letra}: não há essa cadeira")
        if letra not in estado["vagas"]:
            estado["vagas"].append(letra)
    vivas = [x for x in estado["cadeiras"] if x not in estado["vagas"]]
    if len(vivas) < 2:
        erro("com menos de duas cadeiras não há conselho. Leve ao usuário.")
    gravar(pasta, estado)
    destino = pasta / f"rodada-{a.n}"
    pendentes = [x for x in vivas if not (destino / f"{x}.md").exists()]
    if not pendentes:
        print(f"rodada {a.n} já está completa.")
        return 0
    for x in pendentes:
        arquivos_da_rodada(pasta, estado, a.n, x)
    por_fora = [x for x in pendentes if estado["cadeiras"][x]["por_fora"]]
    chamadas = [x for x in pendentes if x not in por_fora]
    destino.mkdir(exist_ok=True)
    esforco = a.esforco or ("high" if estado["modo"] == "completo" and a.n < 3 else "medium")
    minuta = sha(pasta / "minuta.md") if a.n >= 3 else None
    if chamadas:
        print(f"rodada {a.n} · esforço {esforco} · cadeiras {', '.join(chamadas)} em paralelo…", flush=True)
    falhou = False
    with ThreadPoolExecutor(max_workers=3) as grupo:
        futuros = {grupo.submit(chamar, pasta, estado, a.n, x, esforco, a.limite): x for x in chamadas}
        for futuro in as_completed(futuros):
            letra = futuros[futuro]
            texto, motivo, segundos = futuro.result()
            if congelar(pasta) != estado["congelado"] or (minuta and sha(pasta / "minuta.md") != minuta):
                motivo = "o dossiê, o material ou a minuta mudou durante a rodada"
            c = estado["cadeiras"][letra]
            registro = {"rodada": a.n, "letra": letra, "modelo": c["modelo"], "esforco": esforco,
                        "segundos": segundos, "quando": time.strftime("%Y-%m-%d %H:%M:%S"),
                        "dossie": estado["congelado"]["dossie.md"],
                        "resultado": motivo.splitlines()[0] if motivo else "ok"}
            if minuta:
                registro["minuta"] = minuta
            estado["chamadas"].append(registro)
            gravar(pasta, estado)
            if motivo:
                falhou = True
                if texto:
                    (destino / f"{letra}.falha.md").write_text(texto + "\n", encoding="utf-8")
                print(f"\n{letra} FALHOU em {segundos}s: {motivo}", flush=True)
            else:
                (destino / f"{letra}.md").write_text(texto + "\n", encoding="utf-8")
                print(f"\n{letra} ok em {segundos}s: {posicao(texto)}", flush=True)
    if por_fora:
        print(f"\nPor fora do script: {', '.join(por_fora)}. Pegue o despacho com `montar`.")
    if falhou:
        print("\nRepita o mesmo comando para chamar só as cadeiras que faltam.")
    return 4 if falhou else 0


def despacho(a, pasta):
    estado = abrir(pasta)
    conferir_congelado(pasta, estado)
    if a.letra not in estado["cadeiras"]:
        erro(f"não há cadeira {a.letra}")
    lista = arquivos_da_rodada(pasta, estado, a.n, a.letra)
    print(montar(a.n, a.letra, lista, (
        f"Pronto: grave o texto completo, com todas as seções pedidas, em "
        f"{pasta}/rodada-{a.n}/{a.letra}.md, o único arquivo que você cria, e devolva o caminho e a "
        "sua linha de Posição."), prefixo=f"{pasta}/"))
    return 0


def resumo(pasta):
    estado = abrir(pasta)
    conferir_congelado(pasta, estado)
    print(f"modo {estado['modo']} · dossiê sha256 {estado['congelado']['dossie.md']} (confere)")
    for letra, c in estado["cadeiras"].items():
        vaga = " · VAGA" if letra in estado["vagas"] else ""
        print(f"{letra} = {c['cadeira']} · {c['modelo']}{vaga}")
    for r in estado["chamadas"]:
        print(f"rodada {r['rodada']} · {r['letra']} · {r['esforco']} · {r['segundos']}s · {r['resultado']}")
    votos = [r["minuta"] for r in estado["chamadas"] if "minuta" in r and r["resultado"] == "ok"]
    if votos and sha(pasta / "minuta.md") != votos[-1]:
        erro("a minuta mudou depois da última votação: as assinaturas não valem para este texto.")
    return 0


def main():
    for fluxo in (sys.stdout, sys.stderr):
        if hasattr(fluxo, "reconfigure"):
            fluxo.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="acao", required=True)
    sub.add_parser("detectar", help="mostra quais das três CLIs estão instaladas")
    i = sub.add_parser("iniciar", help="sorteia as letras e congela o dossiê e o material")
    i.add_argument("--economico", action="store_true", help="esforço médio e fecho na rodada 2")
    i.add_argument("--cadeira", action="append", default=[], metavar="NOME=MODELO",
                   help="troca o modelo de claude, codex ou antigravity, ou inclui outra cadeira")
    i.add_argument("--sem", action="append", default=[], metavar="NOME", help="tira uma cadeira")
    i.add_argument("--ler", action="append", default=[], metavar="PASTA",
                   help="pasta grande que o dossiê cita e as cadeiras leem no lugar")
    i.add_argument("--por-fora", action="store_true",
                   help="as cadeiras serão abertas por um orquestrador, não pelas CLIs")
    r = sub.add_parser("rodada", help="chama em paralelo as cadeiras que ainda não entregaram")
    r.add_argument("--n", type=int, required=True, choices=[1, 2, 3, 4])
    r.add_argument("--esforco", help="no lugar do esforço do modo")
    r.add_argument("--vaga", action="append", default=[], metavar="LETRA",
                   help="segue sem a cadeira que falhou duas vezes")
    r.add_argument("--limite", type=int, default=30, help="minutos de espera por cadeira (padrão: 30)")
    m = sub.add_parser("montar", help="imprime o despacho de uma cadeira aberta por fora")
    m.add_argument("--n", type=int, required=True, choices=[1, 2, 3, 4])
    m.add_argument("--letra", required=True)
    s = sub.add_parser("resumo", help="cadeiras, tempos e hash, para a ata")
    for x in (i, r, m, s):
        x.add_argument("--pasta", required=True, help="pasta deste conselho")
    a = p.parse_args()
    if a.acao == "detectar":
        return detectar()
    pasta = Path(a.pasta).expanduser().resolve()
    if a.acao == "resumo":
        return resumo(pasta)
    return {"iniciar": iniciar, "rodada": rodada, "montar": despacho}[a.acao](a, pasta)


if __name__ == "__main__":
    raise SystemExit(main())
