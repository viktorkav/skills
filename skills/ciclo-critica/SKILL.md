---
name: ciclo-critica
description: 'Ciclo de construtor e crítico entre IAs de empresas diferentes, com contrato e regra de parada. Uma faz, outra critica só o resultado, e o ciclo termina num ponto combinado antes. Chama Claude Code, Codex e Antigravity pela linha de comando. Use quando o usuário pedir um ciclo de crítica, quiser que uma IA revise o trabalho de outra até ficar pronto, ou tiver uma revisão que nunca termina.'
---

# Ciclo de crítica

A sessão é o **condutor**: fecha um **contrato** com o usuário e roda rodadas de **autor** → **régua** → **crítico** novo → **triagem** até o contrato fechar.

Um crítico novo sempre acha alguma coisa. Por isso a parada se combina antes da rodada 1: o que bloqueia a entrega é uma lista fechada, decisão tomada não volta, e o número de rodadas tem teto.

## Requisitos

- Python 3.9 ou mais novo.
- Pelo menos duas destas CLIs instaladas e conectadas à conta do usuário: Claude Code (`claude`), Codex (`codex`) e Antigravity (`agy`). Cada crítica consome a cota da conta usada.
- Um jeito de gerar a prova do que foi feito: captura de tela, vídeo em quadros, saída de um comando ou o próprio texto.

Nesta skill, `<skill>` é a pasta deste arquivo. Confira o que está disponível:

```sh
python3 <skill>/scripts/critico.py detectar
```

Com uma CLI só, avise o usuário que a revisão perde força, porque autor e crítico tendem a errar juntos. Se ele quiser seguir, use `--mesma-familia` e registre isso no contrato.

## Pasta

Tudo mora em `<pasta da entrega>/ciclo/`: `CONTRATO.md`, `BRIEF-critico.md`, `DECISOES.md`, `RODADAS.md`, o script da régua, `tarefas/rNN.md`, `criticas/rNN.md` e `provas/rNN/`. Os formatos estão em [modelos](references/modelos.md).

## 1. Contrato

Preencha os quatro campos com o pedido do usuário, infira o que for reversível e pergunte o resto de uma vez só, com uma recomendação para cada pergunta. O que você inferiu, ou o usuário pediu para não perguntar, fica escrito em **Premissas** no contrato e volta na entrega.

| Campo | O que fecha |
|---|---|
| **A · Objetivo** | A entrega (o que é, formato, onde fica), a meta numa frase com uma referência concreta de qualidade e o **pronto quando**, observável. |
| **B · Hierarquia** | Até cinco prioridades numeradas, para quando duas brigarem. As **invariantes**: o que o autor não muda e o crítico não pede. Se a entrega já existe, guarde a prova dela em `provas/partida/` e envie ao crítico em toda rodada: ficar pior que a partida numa prioridade é defeito grave. |
| **C · Medidas** | A **régua** (verificações automáticas que passam ou falham), as provas de cada rodada, a escala de grave, médio e menor com exemplos, e a **lista fechada de médios** (M1 a Mn, de quatro a oito itens observáveis). Há sugestões por tipo de entrega no [menu de medidas](references/menu-de-medidas.md). |
| **D · Papéis e teto** | Autor e crítico de **famílias diferentes**. O teto de rodadas abertas (peça simples 4, página 6, obra grande 10 a 12), o de fechamento (2) e o limite de tempo ou custo. |

O autor costuma ser a própria sessão. Para o crítico, prefira a família mais forte no tipo de prova: quem lê bem imagem para tela e vídeo, quem lê bem código para código. O usuário pode escolher.

**Pronto:** os quatro arquivos gravados e a régua rodando sem erro de ambiente.

## 2. Rodada

1. **Autor.** Faz ou corrige a entrega. A partir da segunda rodada, recebe só os achados aprovados na triagem, nunca a crítica inteira.
2. **Régua.** Falhou, volta ao autor sem gastar crítico, e o que ela pegou entra na coluna Régua de `RODADAS.md`. A mesma verificação falhando duas vezes seguidas vai ao usuário com o log.
3. **Provas.** Gere as provas do contrato em `provas/rNN/`. Confira se cada uma mostra a versão atual.
4. **Crítico.** Escreva `tarefas/rNN.md` com a rodada e a fase, e chame um crítico novo:

   ```sh
   python3 <skill>/scripts/critico.py criticar \
     --autor claude --critico codex \
     --tarefa ciclo/tarefas/r01.md \
     --prova ciclo/BRIEF-critico.md --prova ciclo/CONTRATO.md \
     --prova ciclo/DECISOES.md --prova ciclo/provas/r01 \
     --saida ciclo/criticas/r01.md
   ```

   O script copia as provas para uma pasta temporária e abre o crítico ali, em modo de leitura e com a ordem de não olhar fora dela. Com partida, acrescente `--prova ciclo/provas/partida`. Contrato, brief e decisões dizem ao crítico o que julgar; do trabalho, ele vê só o resultado. Não passe como prova o código (salvo quando ele é a entrega), a conversa do autor, as críticas anteriores nem explicação do que "é de propósito". `--modelo` e `--esforco` são opcionais: sem eles, vale o padrão da CLI. A chamada pode levar vários minutos; rode em segundo plano se o seu ambiente cortar comandos longos.
5. **Triagem.** A crítica é um parecer, e quem decide é o condutor. Confira cada achado na prova antes de aceitar e dê a ele um destino:
   - **Aplicar:** vai ao autor.
   - **Recusar:** o achado que a prova desmente, sugestão, pedido contra invariante, reabertura de decisão. No fechamento, também o médio fora da lista.
   - **Levar ao usuário:** o que depende do gosto ou da autoridade dele. Siga com o resto.

   A triagem existe porque alguns modelos aplicam tudo o que recebem, inclusive o pedido errado.

   Crítica sem nenhum achado também se confere: a linha `Examinei:` precisa citar o que aparece em cada prova. Se for vaga ou errada, chame outro crítico, de preferência de outra família, antes de fechar.

**Pronto da rodada:** crítica gravada, todo achado com destino, `DECISOES.md` em dia e uma linha em `RODADAS.md`.

## 3. Convergência

- **Fase aberta:** vale a escala do contrato. A primeira triagem sem grave encerra a fase: sem médio válido, o ciclo fecha; com médio, a próxima rodada já é de fechamento. Bater o teto também leva ao fechamento.
- **Fechamento (F1 e F2):** o médio só conta se couber na lista fechada e passar no **teste do leitor**: uma pessoa concreta erra, se perde ou entende errado. No máximo três por rodada; o resto vira sugestão. Correção que criou defeito novo conta.
- **Fecha** quando a régua passa e a triagem deixa zero grave e zero médio válido.
- **Fim da F2 sem fechar:** o condutor corrige o que for pequeno e roda a régua. O resto vai ao usuário como pendência, com a prova. Só ele estende o ciclo.
- **Limite de tempo ou custo:** pare antes da próxima rodada e mostre o estado.

Três sinais de que o ciclo gira em falso:

- **Vai e volta:** o crítico pede o contrário de uma decisão. A decisão fica, a menos que tenha criado um defeito.
- **Contagem parada:** graves mais médios não caem em duas rodadas. Passe ao autor só o achado mais grave, ou troque o autor ou o crítico de família.
- **Defeito que volta** depois de duas correções: pare essa parte e leve ao usuário com as provas.

Pare também se a CLI do crítico falhar duas vezes seguidas (cota, login ou rede). Diga qual falhou e peça a decisão do usuário antes de trocar de família.

## 4. Entrega

Mostre ao usuário o estado (fechado, fechado à mão ou pendente), os graves e médios de cada rodada, as pendências com a prova, o que foi recusado e por quê, e quem foi autor e crítico. Entrega visual vai com a imagem, ao lado da partida quando houver.
