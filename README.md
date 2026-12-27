# Skills do ViktorKav

> Faz parte da [base de IA do ViktorKav](https://github.com/viktorkav/ia), com prompts, skills e projetos inteiros para usar como ponto de partida.

Coleção de skills reutilizáveis para agentes de IA, em português brasileiro. Cada pasta em `skills/` reúne as instruções e referências de uma skill e pode ser instalada separadamente.

## Disponíveis

| Skill | O que faz |
| --- | --- |
| [broll](skills/broll/SKILL.md) | Pesquisa vídeos no YouTube para ilustrar um roteiro, relaciona cada apoio à fala e, quando solicitado, baixa e confere os arquivos. |
| [ciclo-critica](skills/ciclo-critica/SKILL.md) | Uma IA faz e outra, de outra empresa, critica só o resultado, em rodadas com regra de parada. Chama Claude Code, Codex e Antigravity pela linha de comando. |
| [conselho](skills/conselho/SKILL.md) | Leva uma pergunta a um conselho de três modelos de empresas diferentes (Claude Opus 5.6, GPT-6.3 Astra e Gemini 4 Neon), com pareceres, réplicas cruzadas e votação, e fecha numa conclusão única com ata. Chama Claude Code, Codex e Antigravity pela linha de comando. |
| [youtube-shopping](skills/youtube-shopping/SKILL.md) | Escolhe os produtos de afiliados de um vídeo pelo tema e pela faixa de preço, confere estoque e envio na loja, decide a oferta entre preço e comissão e marca o SKU exato no YouTube Studio. |

A coleção começa com a evolução da [broll-skill](https://github.com/viktorkav/broll-skill), agora sem depender de uma estrutura pessoal de pastas, canal ou formato de roteiro. Novas skills entram em `skills/<nome>/` com seu próprio `SKILL.md` e arquivos de apoio.

## Instalação

Clone o repositório em uma pasta de sua escolha:

```sh
git clone https://github.com/viktorkav/skills.git viktorkav-skills && cd viktorkav-skills
```

Copie a pasta **completa** da skill para o diretório pessoal do seu agente:

| Agente | Destino da pasta `<skill>` |
| --- | --- |
| Claude Code | `~/.claude/skills/<skill>` |
| Codex | `~/.agents/skills/<skill>` |

No macOS ou Linux, execute o bloco abaixo a partir da raiz do clone, trocando `skill_name` pela skill desejada. Para Codex, troque o destino pela alternativa indicada:

```sh
(
  skill_name="broll"  # ou "ciclo-critica", "conselho", "youtube-shopping"
  skill_destination="$HOME/.claude/skills/$skill_name"
  # Para Codex: skill_destination="$HOME/.agents/skills/$skill_name"
  if [ ! -f "skills/$skill_name/SKILL.md" ]; then
    printf '%s\n' 'Execute este bloco na raiz do repositório clonado.' >&2
    exit 1
  fi
  mkdir -p "$(dirname "$skill_destination")" &&
    mkdir "$skill_destination" &&
    cp -R "skills/$skill_name/." "$skill_destination/"
)
```

Se o destino já existir, a cópia para sem sobrescrevê-lo ou criar uma pasta aninhada. Para atualizar, compare as versões e preserve suas alterações antes de substituir a instalação. Atualizar o clone com `git pull` não atualiza a cópia instalada.

No Windows, copie manualmente `skills/<skill>` para `.claude/skills/<skill>` ou `.agents/skills/<skill>` dentro da sua pasta de usuário. Mantenha `SKILL.md` e os arquivos de apoio juntos; se o destino existir, compare antes de substituir.

Os caminhos seguem a documentação de [skills do Claude Code](https://code.claude.com/docs/en/skills) e de [skills do Codex](https://developers.openai.com/codex/skills). Se a skill não aparecer no agente, reinicie a sessão.

## Usar a broll

Forneça um roteiro em texto legível pelo agente, colado na conversa ou em um arquivo que ele consiga ler. Informe se quer somente pesquisa ou também downloads e indique a pasta de saída quando houver arquivos.

Exemplos de pedidos:

```text
Use a skill broll para pesquisar apoios para este roteiro. Quero apenas
links de fontes oficiais e sugestões de trechos; não baixe os vídeos.
```

```text
Use a skill broll para buscar e baixar apoios para roteiro.md na pasta
./apoios. Quero pelo menos 1080p, sem áudio, com um manifesto fala → asset.
```

O fluxo usa fontes oficiais e só inclui fontes alternativas se você pedir. A entrega registra a relação entre fala, vídeo, trecho sugerido, arquivo e estado de verificação. Retomadas conferem o manifesto e os arquivos para evitar duplicações por vídeo, intervalo e formato.

Nos downloads, o padrão é resolução mínima de 1080p, sem áudio e preservação do codec original. Você pode ajustar esses requisitos no pedido. A skill registra lacunas quando não encontra material adequado e só declara um arquivo pronto após verificação técnica e inspeção visual.

## Ferramentas necessárias da broll

- **Pesquisa:** acesso à web ou navegador; também pode usar `yt-dlp` quando disponível. A ausência do CLI não impede uma pesquisa de links.
- **Download:** `yt-dlp` e os executáveis `ffmpeg` e `ffprobe` acessíveis ao agente.
- **Conferência:** capacidade de abrir imagens ou vídeos para inspecionar os arquivos baixados.

O suporte completo do `yt-dlp` ao YouTube usa `yt-dlp-ejs` e um runtime JavaScript compatível. A configuração depende da forma de instalação; consulte as [dependências oficiais do yt-dlp](https://github.com/yt-dlp/yt-dlp#dependencies). Instalar a pasta da skill não instala essas ferramentas.

## Usar a ciclo-critica

Diga o que precisa ficar pronto e, se quiser, quem faz, quem critica e o limite de rodadas ou de tempo.

```text
Use a skill ciclo-critica nesta página de orçamento. Você corrige e o Codex
critica, vendo só as capturas. No máximo 4 rodadas.
```

O agente da sessão fecha um contrato com você: a meta, as prioridades, o que não pode mudar, as verificações automáticas e a lista de defeitos que impedem a entrega. A cada rodada, um crítico novo examina só o resultado. O agente confere cada achado antes de mandar corrigir, e o ciclo para no ponto combinado. A entrega traz os defeitos por rodada, as pendências e o que foi recusado.

Para uma crítica avulsa, sem o ciclo, chame o script direto:

```sh
python3 skills/ciclo-critica/scripts/critico.py criticar \
  --autor claude --critico antigravity \
  --tarefa tarefa.md --prova captura.png --saida critica.md
```

### Ferramentas necessárias da ciclo-critica

- Python 3.9 ou mais novo, sem pacotes extras.
- Pelo menos duas destas CLIs, instaladas e conectadas à sua conta: [Claude Code](https://code.claude.com/docs/en/overview) (`claude`), [Codex](https://developers.openai.com/codex/cli) (`codex`) e [Antigravity](https://antigravity.google) (`agy`). Cada crítica consome a cota da conta usada, e o acesso pela linha de comando depende do seu plano.

A skill foi testada no macOS com as três CLIs.

## Usar o conselho

Faça uma pergunta que se responda com uma posição: escolher entre opções, dar o veredito de uma análise ou dizer sim ou não com condições. Indique o material a ler e, se quiser, a pasta onde o conselho grava os arquivos.

```text
Use a skill conselho: devo migrar o backend de REST para GraphQL agora ou
depois do lançamento? O material está em ./docs/arquitetura.md.
```

O agente da sessão atua como Relator: grava um dossiê neutro e o congela com hash, sorteia as letras das cadeiras, colhe os três pareceres em paralelo, roda as réplicas cruzadas, confere na fonte as objeções factuais, redige a minuta e a leva à votação. A entrega é a conclusão, o placar (unânime, maioria ou voto de minerva), as mudanças de posição, o voto vencido e o caminho da `ata.md`.

Para decisão do dia a dia, peça o **conselho econômico**: esforço médio, duas rodadas e nenhuma votação. São 6 chamadas, contra 9 a 12 do completo.

As cadeiras padrão, em dezembro de 2026, são Claude Opus 5.6, GPT-6.3 Astra e Gemini 4 Neon. Se a sua conta não tem um deles, o agente propõe o equivalente do mesmo provedor e avisa a troca. Você também pode escolher os modelos no pedido.

### Ferramentas necessárias do conselho

- Python 3.9 ou mais novo, sem pacotes extras.
- As CLIs [Claude Code](https://code.claude.com/docs/en/overview) (`claude`), [Codex](https://developers.openai.com/codex/cli) (`codex`) e [Antigravity](https://antigravity.google) (`agy`), instaladas e conectadas à sua conta. Cada chamada consome a cota da conta usada, e o acesso pela linha de comando depende do seu plano. Sem uma delas, o conselho pode seguir com duas cadeiras ou com outra empresa, se você concordar.
- Quem já usa um orquestrador, subagentes ou API pode abrir as cadeiras por lá: a skill imprime o texto de cada despacho.

O material do dossiê é enviado aos três provedores. A skill foi testada no macOS com as três CLIs, no modo econômico e na votação do completo.

## Usar a youtube-shopping

Indique o vídeo (link, ID ou roteiro) e, se quiser, ajuste os padrões: 5 produtos distintos, entre R$ 100 e R$ 3.000, com estoque e envio no Brasil e tolerância de 5% no preço para ficar com a oferta de comissão maior.

```text
Use a skill youtube-shopping para marcar os produtos deste vídeo:
https://youtu.be/... Prefira o meu mouse e o meu controle quando
estiverem disponíveis.
```

A skill parte do tema do vídeo, troca o item fora da faixa por um equivalente dentro dela, confere cada oferta na página atual da loja e descarta a que não confirma estoque nacional. Entre ofertas do mesmo modelo, fica com a mais barata, a menos que outra pague comissão maior custando até 5% a mais. A entrega é a vitrine salva no Studio e um registro com loja, vendedor, preço, comissão e razão de cada produto.

### Ferramentas necessárias da youtube-shopping

- Navegador com acesso ao YouTube Studio de um canal aceito no programa de afiliados do YouTube Shopping.
- Acesso às páginas das lojas para conferir estoque, envio e vendedor.

## Licença

As instruções deste repositório usam a [licença MIT](LICENSE); os vídeos encontrados pela broll continuam sujeitos aos direitos e às condições de uso de seus respectivos titulares.
