# ADR-002 — Regras da carteira
- Taxa de venda: 15% (hipótese); o dashboard mostra com e sem taxa. Compra com PTAX de venda do dia 1; liquidação com PTAX de compra do dia.
- `selado`: booster box da coleção (nome mais curto contendo "Booster Box", sem "Case/Display"); sem preço no dia 1, o selado de maior preço. Unidades inteiras; sobra em caixa rende CDI.
- `cesta_raras`: R$ 100 em cada uma das 10 cartas de maior preço no dia 1 (sem Code Card). Cartas que custam mais de R$ 100 não cabem em unidade inteira e o valor fica em caixa — limitação a discutir no ATAM.
- `propria` (**definir antes do primeiro cálculo, com commit anterior**): sugestão atual = 10 cartas Double Rare+ de maior preço com custo até R$ 100 no dia 1, R$ 100 em cada.
- Preço ausente na avaliação: usa o último observado e marca `preco_carregado`; nada inventado na silver.
