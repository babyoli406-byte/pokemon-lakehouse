# ADR-002 — Regras da carteira

**Status:** aceito. **Atende:** RF-12. **Registro original da regra `propria`:** `docs/adr-002-carteira.md`, commit de 05/12/2026, anterior a qualquer cálculo de carteira (conferir no histórico do GitHub).

- **Taxa de venda:** 15% (hipótese), mostrada com e sem taxa. Compra com a PTAX de venda do dia 1; liquidação com a PTAX de compra do dia.
- **`selado`:** booster box da coleção (nome mais curto contendo "Booster Box", sem "Case" ou "Display"); sem preço no dia 1, o selado de maior preço com preço. Unidades inteiras; a sobra fica em caixa e rende CDI.
- **`cesta_raras`:** R$ 100 em cada uma das 10 cartas de maior preço no dia 1 (sem Code Card). Cartas que custam mais de R$ 100 não cabem em unidade inteira e o valor fica em caixa; é uma limitação a discutir no ATAM.
- **`propria`** (definida em 05/12/2026, antes de qualquer cálculo de carteira): R$ 100 em cada uma das 10 cartas Double Rare ou melhores de maior preço no dia 1 que custem até R$ 100 cada, em unidades inteiras; a sobra fica em caixa e rende CDI. Justificativa: a `cesta_raras` não consegue comprar as cartas mais caras com R$ 100 cada, e esta carteira testa se as raras mais acessíveis valorizam mais que o selado e o CDI. A composição usa só preços do dia 1, sem informação do futuro.
- **`dolar` e `cdi`:** R$ 1.000 convertidos pela PTAX de venda do dia 1 e guardados em dólar; R$ 1.000 a juros compostos pela taxa do CDI de cada dia útil.
- **Preço ausente na avaliação:** usa o último observado e marca `preco_carregado`; nada é inventado na silver.
