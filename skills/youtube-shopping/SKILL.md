---
name: youtube-shopping
description: Escolhe e marca os produtos do YouTube Shopping de um vídeo, com seleção pelo tema dentro da faixa de preço, conferência de estoque e envio na loja, regra de preço contra comissão, marcação da oferta exata no YouTube Studio e registro de cada escolha. Use também para revisar ou trocar os produtos de um vídeo já enviado.
---

# Produtos do YouTube Shopping

Monte a vitrine de afiliados de um vídeo com produtos que quem assiste consegue
comprar: ligados ao tema, numa faixa de preço acessível e na oferta que a
própria loja confirma. Comprar, reservar estoque e aceitar termos do programa
de afiliados ficam com o usuário; registre a ação que ele precisa fazer e siga
com o resto.

## Padrões ajustáveis

| Parâmetro | Padrão |
| --- | --- |
| Quantidade | 5 produtos distintos por vídeo |
| Faixa de preço | R$ 100 a R$ 3.000 por produto |
| Mercado | Brasil: estoque e envio nacionais |
| Tolerância por comissão | 5% acima do menor preço |
| Preferidos | os produtos que o usuário indicar como recorrentes |

O pedido e as instruções do projeto prevalecem sobre esses padrões. Em outro
mercado, troque moeda, país de estoque e envio pelos do público do canal.

## 1. Entender o vídeo

Leia o que houver do vídeo: título, descrição, roteiro ou transcrição. Anote o
tema e os objetos que aparecem ou são citados (equipamento usado, jogo jogado,
ferramenta mostrada). Confirme no pedido a quantidade, a faixa e os preferidos.

**Pronto quando:** há uma lista de temas de produto e os parâmetros definidos.

## 2. Levantar candidatos

- Comece pelos produtos pertinentes ao tema; complete com os preferidos do
  usuário e com populares do nicho do canal no catálogo que o Studio exibe.
- Mantenha cada produto dentro da faixa. Quando o item mais ligado ao tema
  estiver fora dela, procure o equivalente dentro: o computador de R$ 20 mil
  usado no vídeo vira o monitor de 144 Hz que aparece na tela; o acessório de
  R$ 40 dá lugar a um modelo da faixa. Item caro não vende, item barato quase
  não gera comissão.
- Cada produto conta uma vez: variantes do mesmo modelo, ou o mesmo modelo em
  lojas diferentes, não completam a quantidade.
- Levante candidatos além da quantidade pedida, porque parte cai na conferência.

## 3. Conferir cada oferta na loja

Abra a página atual da loja pelo Studio ("Acessar a loja") e leia estoque,
origem do envio, vendedor e reputação. Uma oferta é **elegível** quando a loja
confirma estoque no país e envio nacional.

- Vale o que a loja mostra: o Studio pode exibir como disponível um produto que
  a loja já marca como esgotado.
- Selo da plataforma ("Vendido por Mercado Livre", MercadoLíder) não prova
  estoque nacional. Aviso de compra internacional, ou origem e vendedor que não
  se confirmam (página que pede login para mostrar), tiram a oferta da disputa.
- Compare só ofertas **comparáveis**: mesmo modelo, especificação e variante.
  Kit, usado, acessório e outra capacidade são produtos diferentes.

**Pronto quando:** cada oferta candidata tem estoque, envio, vendedor e preço
lidos na loja, ou está fora com o motivo anotado.

## 4. Escolher a oferta de cada produto

1. `P_min` é o menor preço entre as ofertas elegíveis e comparáveis; ela é a
   escolha padrão.
2. Uma oferta de **comissão maior** vence se custar até 5% acima de `P_min`
   (`preço ≤ 1,05 × P_min`). Compare sempre com `P_min`, sem encadear a
   tolerância de uma oferta para a seguinte. Comissão não exibida mantém a
   escolha pelo preço.
3. Comissão igual: menor preço; persistindo o empate, a loja mais confiável e
   com disponibilidade.

Se não houver a quantidade pedida de produtos elegíveis, marque os que houver e
registre a lacuna com a limitação observada, em vez de completar com oferta não
conferida.

## 5. Marcar no YouTube Studio

Siga [references/youtube-studio.md](references/youtube-studio.md): marcar a
oferta exata (o SKU validado, não a seleção automática), salvar e reabrir.

## 6. Conferir e registrar

Reabra o vídeo pelo ID e confira cada produto marcado contra a escolha: nome
completo, SKU e loja. Depois registre, por vídeo, onde o projeto guarda as
notas de publicação (sem lugar definido, entregue na resposta):

- por produto: nome e modelo, SKU ou opção, loja, vendedor, evidência de
  estoque e envio, preço, comissão, ID ou URL e a razão da escolha;
- `P_min` e os preços comparados;
- ofertas descartadas e o motivo (origem internacional, esgotado, fora da faixa);
- lacunas e ações que ficaram com o usuário.

Dado que a interface não mostra fica como "não exibido".

**Pronto quando:** os produtos estão salvos e conferidos depois de reabrir o
vídeo, e o registro traz a identidade e a razão de cada um.
