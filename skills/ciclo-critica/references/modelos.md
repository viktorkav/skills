# Modelos dos arquivos

Preencha cada `<…>` com o que o contrato fechou.

## CONTRATO.md

```markdown
# Contrato · <entrega>

Pedido: "<texto do usuário>".

## Meta
<Uma frase, com uma referência concreta de qualidade.>

**Pronto quando:** <condição observável>, a régua passa e a triagem deixa zero grave e zero médio válido.

## Prioridades (nesta ordem, quando duas brigarem)
1. <…>

## Invariantes (o autor não muda; o crítico não pede)
- <…>

## Premissas
- <o que você decidiu sem perguntar>

## Régua
`<comando>`: falha com <verificações e limites>.

## Escala
- **Grave:** <o que qualquer pessoa nota em segundos, ou a entrega falha no que existe para fazer; exemplos>.
- **Médio:** <nota quem olha com atenção; no fechamento, só a lista M1 a Mn do brief>.
- **Menor:** <só aparece lado a lado ou com medição>.

## Teto
- Fase aberta: até <n> rodadas. Fechamento: 2.
- Limite: <tempo ou custo, ou "sem limite fixo">.

## Papéis
- Autor: <família · modelo>.
- Crítico: <família · modelo>, novo a cada rodada.
```

## BRIEF-critico.md

```markdown
# Brief do crítico · <entrega>

Você é <o especialista que julgaria esta entrega numa revisão séria>.

## O que você vê
- `CONTRATO.md`: meta, escala e invariantes. Respeite as invariantes.
- `DECISOES.md`: decisões fechadas. Nada ali volta como defeito. Se uma correção não resolveu ou criou outro problema, aponte como regressão, citando a linha.
- `<pasta de provas>`: <o que é cada arquivo>.
- `partida/`, quando existe: a entrega antes do ciclo. Onde ficou pior, diga.

Julgue pelo que o usuário final vê e faz.

## O que avaliar
1. <pergunta do domínio>

## Fechamento (só quando a tarefa disser "fechamento")
Médio só vale se couber num destes itens e passar no teste do leitor (diga quem erra, se perde ou entende errado):
- M1 · <nome>: <condição observável>.
No máximo três médios. O que "ficaria melhor" vai em Sugestões.

## Como devolver
Uma linha de veredito. Uma linha `Examinei:` com cada prova aberta e um detalhe concreto que você viu nela. Depois os defeitos, do mais severo ao menor, cada um com severidade, confiança (alta ou média), onde está, a **prova** (o trecho, a medida ou a região da imagem), o que está errado e o que resolve. Achado sem prova vai em Sugestões. O que está bom fica sem menção. Depois `## Sugestões`. Última linha:
GRAVES: n · MÉDIOS: n · MENORES: n · SUGESTÕES: n
```

## tarefas/rNN.md

```markdown
Rodada <NN>, fase <aberta ou fechamento>. Leia `BRIEF-critico.md` e siga o que ele pede, com as provas da pasta `<rNN>`.
```

## DECISOES.md

Uma linha por decisão fechada, em ordem e sem justificar o autor:

```markdown
# Decisões fechadas · <entrega>

- r01 · Total não batia com a soma → aplicado: o total soma os três itens.
- r02 · Trocar a cor do botão → recusado: identidade é invariante.
- r03 · Ordem das etapas → resposta do usuário: mantém a atual.
```

## RODADAS.md

```markdown
# Rodadas · <entrega>

| Rodada | Fase | Régua | Crítico | Graves | Médios | Menores | Destino |
|---|---|---|---|---:|---:|---:|---|
| r01 | aberta | 2 falhas corrigidas | Codex | 3 | 5 | 2 | 6 aplicados, 4 recusados |
```
