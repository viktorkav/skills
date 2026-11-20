---
name: conselho
description: 'Conselho de três modelos de ponta (Fable, Astra e Carbon) que delibera sobre um assunto, uma análise ou uma decisão e fecha numa conclusão única. Use quando o usuário pedir o conselho, ou quiser uma decisão revisada por mais de um modelo.'
---

# Conselho

Três **cadeiras** deliberam sobre uma pergunta e assinam uma conclusão única. A sessão é o **Relator**: instrui o processo, confere na fonte o que as cadeiras disputam, redige o que elas decidiram e fala com o usuário. A posição é das cadeiras; o Relator escreve com o que está nos pareceres e nas réplicas, e as cadeiras votam o texto dele.

## Requisitos

- Acesso a modelos de três provedores, por subagentes, por um orquestrador multi-provedor ou por API.
- Leitura e escrita de arquivos numa pasta compartilhada pelas cadeiras.
- Pesquisa na web, quando a pergunta depender de fatos de fora do Material.

## Cadeiras

| Família | Provedor | Esforço |
|---|---|---|
| Fable | Anthropic (Claude) | raciocínio alto |
| Astra | OpenAI (GPT) | raciocínio alto |
| Carbon | Google (Gemini) | raciocínio alto |

- **Modelo:** o de versão mais alta de cada família entre os que o ambiente oferece. As três cadeiras vêm de provedores diferentes; é isso que dá ao conselho olhares independentes. O usuário pode trocar a composição (outras famílias ou modelos), desde que sejam três cadeiras de provedores distintos sempre que possível.
- **Letra sorteada.** A cada conselho o Relator sorteia quem é A, B e C (`python3 -c "import random; f=['Fable','Astra','Carbon']; random.shuffle(f); print(dict(zip('ABC', f)))"`). Arquivos e despachos tratam a cadeira pela letra, para que um parecer pese pelo argumento; o sorteio aparece na ata.
- **Agente novo a cada rodada.** Cada despacho abre um agente sem memória das rodadas anteriores: a cadeira do mesmo provedor da sessão pelo subagente nativo, com modelo e esforço declarados; as outras pela ferramenta de delegação do ambiente (orquestrador multi-provedor, CLI do outro agente ou API), com provedor, modelo e esforço explícitos e título `Conselho · cadeira <letra> · rodada <n>`. Os três despachos de uma rodada saem juntos, em paralelo.
- **Cota esgotada** num provedor: despachar a cadeira por outra conta ou instância do mesmo provedor, se houver.
- **Cadeira atrasada.** Quando duas voltaram, o Relator confere o arquivo da terceira no disco: completo, vale como entrega, e a tarefa pendente é cancelada.
- **Cadeira que falha** (volta com erro ou sem arquivo): redespachar uma vez. A que devolve só texto tem o arquivo gravado pelo Relator. Na segunda falha o conselho segue com duas cadeiras, e a ata abre com a cadeira vaga e o motivo.

Todo despacho abre com as **regras da cadeira**, depois traz o bloco da rodada:

```
Você ocupa a cadeira <letra> de um conselho de três modelos, identificados só pela letra.
- Seu trabalho é ler, pesquisar e gravar um único arquivo: <pasta>/rodada-<n>/<letra>.md.
- Na pasta do conselho, leia só os arquivos que este despacho lista.
- Cada fato que você usar leva o caminho ou a URL e o trecho literal que o sustenta.
- Caminho que a ferramenta de arquivo negar se lê e se grava pelo shell.
- Não use `rm` nem apague arquivos; temporário fica onde está.
- Pronto: o arquivo existe com todas as seções pedidas. Devolva o caminho e a sua linha de Posição.
```

## 1. Instruir

Pasta do conselho: `<raiz>/<AAAA-MM-DD>-<slug>/`, onde `<raiz>` é a pasta que o usuário indicar; sem indicação, `conselho/` no diretório de trabalho. O Relator grava nela o `dossie.md`:

| Seção | Conteúdo |
|---|---|
| **Pergunta** | uma frase que se responde com uma posição: a escolha entre opções, o veredito de uma análise, um sim ou não com condições |
| **Contexto** | os fatos que a conversa trouxe e as cadeiras não têm, cada um com a origem (o usuário disse, arquivo, URL) |
| **Material** | caminhos absolutos e URLs a ler |
| **Opções** | as que já estão na mesa, cada uma descrita nos termos de quem a defenderia; as cadeiras podem propor outra |
| **Critérios e restrições** | o que a resposta precisa respeitar: prazo, custo, o que não muda |
| **Uso** | o que o usuário fará com a conclusão |

O dossiê é **neutro**: traz fatos e a pergunta. A resposta que a sessão ou o usuário preferem fica com o Relator.

Pedido que cabe em duas perguntas diferentes: confirmar com o usuário qual delas, antes de gravar. Cadeira sem provedor disponível no ambiente: avisar o usuário e esperar a decisão dele (trocar a família, seguir com duas cadeiras ou desistir).

**Concluído:** dossiê gravado, respondível por quem leia só ele e o Material; letras sorteadas; três cadeiras disponíveis ou a composição combinada com o usuário.

## 2. Pareceres (rodada 1)

Cada cadeira responde sozinha.

```
- Leia: <pasta>/dossie.md e o material que ele lista. Pesquise o que faltar.
- Seções do parecer:
  **Posição** — uma frase que responde à Pergunta. "Depende" vale com a condição e a resposta em cada ramo.
  **Fundamentos** — do mais forte ao mais fraco, cada um com a evidência.
  **Premissas** — o que você assumiu sem conseguir conferir.
  **Contra mim** — o melhor argumento contra a sua posição.
  **O que me faria mudar** — fatos ou condições observáveis.
  **Confiança** — alta, média ou baixa, com o motivo.
Pedido: responda à Pergunta do dossiê com a sua melhor posição e comprometa-se com ela.
```

**Concluído:** três pareceres em `rodada-1/`, lidos pelo Relator, cada Posição respondendo à Pergunta. A que não responde volta à cadeira, em despacho novo.

## 3. Réplicas (rodada 2)

Cada cadeira examina os outros dois pareceres e revê a própria posição. A réplica roda em todo conselho, também quando as três Posições coincidem: é a única revisão cruzada, e a que acha a premissa errada comum aos três.

```
- Leia: <pasta>/dossie.md, o seu parecer (rodada-1/<letra>.md) e os das outras cadeiras (rodada-1/<x>.md, rodada-1/<y>.md).
- Seções da réplica:
  **Divergências** — uma linha por ponto: o que cada cadeira sustenta.
  **Exame** — de cada outro parecer, o argumento mais forte e o mais fraco, com o motivo. Confira na fonte o fato que decide uma divergência.
  **Acordo** — o que os três pareceres sustentam e sobreviveu ao exame.
  **Posição** — uma frase, aberta por "Mantenho" ou "Mudo", com o argumento ou o fato que causou isso.
  **Conclusão que eu assino** — até dez linhas que você aceitaria como conclusão do conselho inteiro, com as condições.
  **Inegociável** — o que a conclusão precisa conter para ter a sua assinatura.
Pedido: pese cada parecer pelo argumento e pela evidência. Posição muda diante de argumento ou fato melhor que o seu, e a réplica diz qual foi.
```

**Concluído:** três réplicas em `rodada-2/`, lidas pelo Relator.

## 4. Conclusão

**Fonte antes da contagem.** O Relator confere na fonte toda objeção factual das réplicas que, procedente, mudaria a ação recomendada. Opção que contradiz o trecho sai. Fonte que não resolve vira conclusão condicional: o que fazer em cada cenário e a verificação que escolhe o ramo. Maioria e voto de minerva escolhem só entre as opções que sobrevivem a essa conferência.

O Relator grava a `minuta.md`, com cada frase sustentada por um trecho de réplica:

- **Conclusão:** responde à Pergunta, na forma que o Uso do dossiê pede.
- **Conferência:** para cada objeção conferida, a premissa contestada, o trecho literal com o caminho ou a URL e o efeito na decisão.
- **Fundamentos:** cada um com as letras que o sustentam.
- **Condições:** o que precisa valer, e o fato que mudaria a conclusão.
- **Divergências:** como a minuta fechou cada uma. Entre as opções que sobrevivem à conferência, vale a posição de duas cadeiras; com três posições, a de melhor evidência, e a minuta diz o critério.

**Ratificação (rodada 3):** as três cadeiras votam a minuta.

```
- Leia: <pasta>/dossie.md, as três réplicas (rodada-2/A.md, B.md e C.md; a sua é <letra>.md) e <pasta>/minuta.md.
- Seções do voto:
  **Posição** — "ASSINO", "EMENDO" ou "VOTO VENCIDO".
  **Emendas** — só para "EMENDO". Para cada uma: o trecho literal da minuta, o texto que o substitui e o motivo. Emende o que impede a sua assinatura: a minuta descreve mal uma réplica, omite um Inegociável ou aplica mal a conferência na fonte.
  **Voto de reserva** — só para "EMENDO": "ASSINO" ou "VOTO VENCIDO", o voto que vale se a emenda não for aplicada.
  **Divergência** — só para "VOTO VENCIDO", inclusive o de reserva: a sua divergência em até cinco linhas.
Pedido: vote a minuta.
```

O Relator aplica as emendas que conferem na fonte e cabem no Inegociável das outras cadeiras. Cada assinatura vale para a versão que a cadeira leu:

- **Minuta inalterada:** fecha na rodada 3, com os votos dados e os votos de reserva de quem emendou.
- **Minuta alterada:** ganha ao fim a seção **Emendas aplicadas** (de quem, o trecho antes e o depois) e vai à **segunda e última votação (rodada 4)**, com as três cadeiras:

```
Esta é a segunda e última votação: a minuta foi emendada depois da rodada 3.
- Leia: <pasta>/minuta.md, que termina na seção "Emendas aplicadas", e o seu voto da rodada 3 (rodada-3/<letra>.md).
- Seções do voto:
  **Posição** — "ASSINO" ou "VOTO VENCIDO".
  **Divergência** — só para "VOTO VENCIDO": a sua divergência em até cinco linhas.
Pedido: vote o texto emendado.
```

Placar final, pela última votação:

- Três assinaturas: conclusão **unânime**.
- Duas: conclusão por **maioria**, com voto vencido.
- Menos de duas: o Relator decide pelo **voto de minerva**, declarado como tal, com as três posições e o fato que as separa.

**Concluído:** uma minuta final e o placar: unânime, maioria ou voto de minerva.

## 5. Ata

O Relator grava a `ata.md` e responde ao usuário com os mesmos textos:

| Seção | Na ata | Na resposta ao usuário |
|---|---|---|
| **Pergunta** | a do dossiê | sim |
| **Conclusão** | o texto ratificado, literal | sim |
| **Placar** | de origem: a divisão das Posições da rodada 1 (3–0, 2–1 ou 1–1–1), por parte da Pergunta quando ela tiver mais de uma; final: unânime, maioria ou voto de minerva; o sorteio letra → modelo; cadeira vaga | sim |
| **Mudanças** | cada cadeira que mudou de posição e o argumento ou o fato que causou a mudança | sim |
| **Voto vencido** | literal, com o modelo que o deu | sim |
| **Condições** | as da minuta | o fato que mudaria a conclusão |
| **Percurso** | a Posição de cada cadeira em cada rodada e as emendas aplicadas | não |
| **Papéis** | papel · modelo · esforço de cada despacho, redespachos e trocas | uma linha |

A resposta fecha com o caminho da ata.

**Concluído:** ata gravada; a resposta ao usuário traz a conclusão, o placar de origem e o final, e o caminho.
