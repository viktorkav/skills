---
name: conselho
description: 'Conselho de três modelos de ponta de empresas diferentes (por padrão Claude Opus 5.6, GPT-6.3 Astra e Gemini 4 Neon) que delibera sobre um assunto, uma análise ou uma decisão e fecha numa conclusão única. Funciona só com as CLIs do Claude Code, do Codex e do Antigravity. Use quando o usuário pedir o conselho, ou quiser uma decisão revisada por mais de um modelo.'
---

# Conselho

Três **cadeiras** deliberam sobre uma pergunta e votam. A sessão é o **Relator**: instrui o processo, confere na fonte o que as cadeiras disputam, redige o que elas decidiram e fala com o usuário. A posição é das cadeiras; o Relator escreve com o que está nos pareceres e nas réplicas.

## Requisitos

- Python 3.9 ou mais novo, sem pacotes extras.
- As CLIs Claude Code (`claude`), Codex (`codex`) e Antigravity (`agy`), instaladas e conectadas à conta do usuário. Cada chamada consome a cota da conta usada. Sem uma delas, veja [Outro jeito de abrir as cadeiras](#outro-jeito-de-abrir-as-cadeiras).

Nesta skill, `<skill>` é a pasta deste arquivo e `<pasta>` é a pasta do conselho. Confira o que está disponível:

```sh
python3 <skill>/scripts/cadeiras.py detectar
```

## Cadeiras

| Cadeira | Modelo padrão | Nome na CLI |
|---|---|---|
| `claude` | Claude Opus 5.6 | `claude-opus-5-6` |
| `codex` | GPT-6.3 Astra | `gpt-6.3-astra` |
| `antigravity` | Gemini 4 Neon | `gemini-4-neon` |

Este é o padrão de dezembro de 2026. Quem não tem um desses modelos usa o equivalente do mesmo provedor, o mais forte que a conta oferece (`agy models` lista os do Antigravity; no Claude Code e no Codex, o comando `/model`). O usuário também pode escolher outros. **Troca se avisa:** diga qual modelo saiu e qual entrou antes de sortear, e registre na ata. As três cadeiras vêm de empresas diferentes, porque é isso que dá ao conselho olhares independentes.

| Modo | Quando | Esforço | Fecha |
|---|---|---|---|
| **Completo** | decisão difícil de desfazer | alto nas rodadas 1 e 2, médio na votação | com minuta votada, em 9 a 12 chamadas |
| **Econômico** | decisão operacional, ou quando o usuário pedir | médio | na rodada 2, sem votação, em 6 chamadas |

Escolha o modo pelo peso da decisão e diga ao usuário qual foi. `--esforco xhigh` numa rodada só compensa em pergunta técnica pesada: a espera cresce muito.

## 1. Instruir

Crie `<pasta>` como `<raiz>/<AAAA-MM-DD>-<assunto>/`, onde `<raiz>` é a que o usuário indicar ou `conselho/` no diretório de trabalho. Grave nela o `dossie.md`:

| Seção | Conteúdo |
|---|---|
| **Pergunta** | uma frase que se responde com uma posição: a escolha entre opções, o veredito de uma análise, um sim ou não com condições |
| **Contexto** | os fatos que a conversa trouxe e as cadeiras não têm, cada um com a origem (o usuário disse, arquivo, URL) |
| **Material** | o que ler: arquivos copiados para `<pasta>/material/` e citados por esse caminho, URLs e, para pasta grande demais para copiar, o caminho absoluto |
| **Opções** | as que já estão na mesa, cada uma descrita nos termos de quem a defenderia; as cadeiras podem propor outra |
| **Critérios e restrições** | o que a resposta precisa respeitar: prazo, custo, o que não muda |
| **Uso** | o que o usuário fará com a conclusão |

O dossiê é **neutro**: traz fatos e a pergunta. A resposta que a sessão ou o usuário preferem fica com o Relator. Pedido que cabe em duas perguntas diferentes se confirma com o usuário antes de gravar. O material vai para os três provedores: arquivo com senha, chave ou dado de terceiro só entra com o ok do usuário.

Depois, sorteie as letras e congele o dossiê:

```sh
python3 <skill>/scripts/cadeiras.py iniciar --pasta <pasta>
```

Acrescente `--economico` para esse modo, `--cadeira codex=<modelo>` para trocar um modelo e `--ler <pasta grande>` para cada pasta citada pelo caminho absoluto. As cadeiras são tratadas pela letra, para que um parecer pese pelo argumento, e o sorteio aparece na ata.

O script grava o hash SHA-256 do dossiê e do material e recusa a rodada se algo mudar: um voto só vale para o texto que a cadeira leu. Pergunta, premissa ou material novo abre outra pasta, com pareceres novos.

**Concluído:** dossiê respondível por quem leia só ele e o Material; letras sorteadas; hash impresso.

## 2. Pareceres (rodada 1)

```sh
python3 <skill>/scripts/cadeiras.py rodada --pasta <pasta> --n 1
```

As três cadeiras respondem ao mesmo tempo, cada uma sem ver as outras. Cada chamada abre um agente novo, só de leitura e com acesso à web, numa pasta temporária que contém apenas os arquivos da rodada; o script grava o que voltar em `<pasta>/rodada-1/<letra>.md`. A rodada pode passar de dez minutos: rode em segundo plano se o seu ambiente cortar comandos longos. O texto que cada cadeira recebe está em [despachos](references/despachos.md).

**Cadeira que falha** (erro, cota, tempo esgotado ou resposta sem as seções): o script diz o motivo e guarda o que veio em `<letra>.falha.md`. Repita o mesmo comando, que ele chama só quem falta. Na segunda falha, avise o usuário e siga com duas cadeiras, passando `--vaga <letra>` na rodada seguinte; a ata abre com a cadeira vaga e o motivo. Trocar de modelo no meio pede um conselho novo.

**Concluído:** pareceres lidos pelo Relator, cada Posição respondendo à Pergunta. O que não responde sai da pasta e a cadeira é chamada de novo.

## 3. Réplicas (rodada 2)

O mesmo comando, com `--n 2`. Cada cadeira examina os outros pareceres e revê a própria posição. A réplica roda em todo conselho, também quando as Posições coincidem: é a única revisão cruzada, e a que acha a premissa errada comum a todas.

**Concluído:** réplicas lidas pelo Relator.

## 4. Conclusão

**Fonte antes da contagem.** O Relator confere na fonte toda objeção factual das réplicas que, procedente, mudaria a ação recomendada. Conta se refaz. Opção que contradiz a fonte sai. Fonte que não resolve vira conclusão condicional: o que fazer em cada cenário e a verificação que escolhe o ramo. Maioria e voto de minerva escolhem só entre as opções que sobrevivem a essa conferência.

O texto da conclusão tem estas partes, com cada frase sustentada por um trecho de réplica ou pela conferência:

- **Conclusão:** responde à Pergunta, na forma que o Uso do dossiê pede.
- **Conferência:** para cada objeção conferida, a premissa contestada, o trecho literal com o caminho ou a URL e o efeito na decisão.
- **Fundamentos:** cada um com as letras que o sustentam.
- **Condições:** o que precisa valer, e o fato que mudaria a conclusão.
- **Divergências:** como cada uma foi fechada. Entre as opções que sobrevivem à conferência, vale a posição de duas cadeiras; com três posições, a de melhor evidência, com o critério declarado.

### Modo econômico

O Relator redige a conclusão a partir das seções "Conclusão que eu assino" e "Inegociável" das réplicas e vai direto para a ata. O placar final é a divisão das Posições da rodada 2, com a marca **sem ratificação**: as cadeiras não leram o texto final. Inegociável que ficou de fora aparece na ata, com o motivo.

### Modo completo

Grave a conclusão em `<pasta>/minuta.md` e rode `--n 3`: as cadeiras votam "ASSINO", "EMENDO" ou "VOTO VENCIDO". Aplique as emendas que conferem na fonte e cabem no Inegociável das outras cadeiras. Cada assinatura vale para a versão que a cadeira leu:

- **Minuta inalterada:** fecha na rodada 3, com os votos dados e os votos de reserva de quem emendou.
- **Minuta alterada:** ganha ao fim a seção **Emendas aplicadas** (de quem, o trecho antes e o depois) e vai à segunda e última votação, com `--n 4`.

Placar final, pela última votação:

- Todas assinam: conclusão **unânime**.
- Duas de três: conclusão por **maioria**, com voto vencido.
- Menos de duas: o Relator decide pelo **voto de minerva**, declarado como tal, com as posições e o fato que as separa.

**Concluído:** texto final e placar.

## 5. Ata

`python3 <skill>/scripts/cadeiras.py resumo --pasta <pasta>` confere os hashes e lista sorteio, modelo, esforço, tempo e falhas de cada chamada. Grave a `ata.md` e responda ao usuário com os mesmos textos:

| Seção | Na ata | Na resposta ao usuário |
|---|---|---|
| **Pergunta** | a do dossiê, com o hash | sim |
| **Conclusão** | o texto final, literal | sim |
| **Placar** | de origem: a divisão das Posições da rodada 1 (3–0, 2–1 ou 1–1–1), por parte da Pergunta quando ela tiver mais de uma; final: unânime, maioria, voto de minerva ou sem ratificação; o sorteio letra → modelo; cadeira vaga | sim |
| **Mudanças** | cada cadeira que mudou de posição e o argumento ou o fato que causou a mudança | sim |
| **Voto vencido** | literal, com o modelo que o deu | sim |
| **Condições** | todas | o fato que mudaria a conclusão |
| **Percurso** | a Posição de cada cadeira em cada rodada e as emendas aplicadas | não |
| **Papéis** | modelo, esforço e tempo de cada chamada, repetições e trocas de modelo | uma linha |

**Concluído:** ata gravada; a resposta traz a conclusão, o placar de origem e o final, e o caminho da ata.

## Outro jeito de abrir as cadeiras

- **Orquestrador, subagentes ou API:** use `iniciar --por-fora`. Para cada cadeira, `montar --pasta <pasta> --n <rodada> --letra <letra>` imprime o despacho com os caminhos absolutos. Abra um agente novo por cadeira e rodada, as três juntas, com modelo e esforço declarados. Agente que devolve só texto tem o arquivo gravado pelo Relator.
- **Falta uma das empresas:** avise o usuário e espere a decisão. `--sem antigravity` segue com duas cadeiras; `--sem antigravity --cadeira grok=<modelo>` põe outra empresa no lugar, aberta por fora com `montar`, enquanto `rodada` chama as outras duas.
- **Comando direto**, para uma cadeira avulsa, com o pedido em `pedido.txt` e a pasta atual contendo só o que ela pode ler:

  ```sh
  claude -p --safe-mode --no-session-persistence --permission-mode dontAsk \
    --tools "Read,Glob,Grep,WebSearch,WebFetch" --allowedTools "Read,Glob,Grep,WebSearch,WebFetch" \
    --model claude-opus-5-6 --effort high < pedido.txt > parecer.md

  codex exec --skip-git-repo-check --ephemeral --ignore-user-config --no-read-memories \
    --sandbox read-only --web-search live --model gpt-6.3-astra --effort high \
    -o parecer.md - < pedido.txt

  agy --mode plan --sandbox --model gemini-4-neon --effort high \
    --print "$(cat pedido.txt)" < /dev/null > parecer.md
  ```

  Termine o `pedido.txt` com "Não responda com plano, resumo nem pedido de aprovação: devolva só o texto completo." Sem isso, o `agy` pode devolver um plano no lugar do parecer. Nele, deixe também `--disable-slash-commands` de fora: ela anula o `--mode plan`, e a cadeira passa a poder gravar arquivos.
