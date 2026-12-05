# Especificação

Notação: **Dado / Quando / Então**. Cada requisito aponta o objetivo que atende (docs/01_objetivos_negocio.md).

## Requisitos funcionais

**RF-01 Coleta diária** (OBJ-01). Dado que o TCGCSV atualizou, quando o job roda depois das 20h UTC, então produtos e preços da coleção 23381 são buscados com `User-Agent` próprio.

**RF-02 Bruto imutável** (OBJ-01, OBJ-07). Dado que já existe a chave `raw/tcgplayer/group_id=<id>/data=<dia>/prices.json`, quando o coletor tenta gravar de novo, então a gravação é recusada e o conteúdo original permanece.

**RF-03 PTAX e CDI no bruto** (OBJ-02, OBJ-06). Dado o dia de coleta, quando o job roda, então a resposta original do Banco Central (PTAX e CDI) é gravada em `raw/bcb_ptax/` e `raw/bcb_cdi/` na partição da coleção, sem alteração.

**RF-04 Silver no contrato** (OBJ-01). Dado o bruto, quando a silver é gerada, então existem `colecao`, `produto` e `preco_diario` (e `cambio_diario`, `cdi_diario`) em Parquet com os tipos do contrato; registros inválidos vão para `quarentena/` com o motivo; preço ausente fica nulo.

**RF-05 Gold dimensional** (OBJ-02 a OBJ-06). Dada a silver de todas as coleções, quando a gold é construída, então existem `fato_preco_diario`, `fato_cambio_diario` e as dimensões de produto, coleção, data e acabamento.

**RF-06 Conversão para reais** (OBJ-02). Dado um preço em US$ no dia D, quando é convertido, então usa a PTAX de venda de D ou do último dia útil anterior, nunca de data posterior; fim de semana e feriado usam a cotação anterior.

**RF-07 Pergunta 1** (OBJ-02). Dado o período escolhido, quando a aluna abre a aba, então vê as 10 maiores altas e baixas em R$ (cartas acima de US$ 1 no primeiro dia, sem Code Card), com imagem, link do produto e a variação decomposta em efeito carta, efeito câmbio e efeito cruzado.

**RF-08 Pergunta 2** (OBJ-03). Quando a aluna abre a aba, então vê o índice base 100 dos selados e das cartas Double Rare ou melhores da coleção.

**RF-09 Pergunta 3** (OBJ-04). Quando a aluna abre a aba, então vê o índice base 100 do valor de um exemplar de cada carta de todas as coleções da turma e da PTAX, com a coleção dela destacada.

**RF-10 Pergunta 4** (OBJ-05). Quando a aluna abre a aba, então vê a participação de cada raridade no valor da coleção e o número de cartas que somam 80%.

**RF-11 Pergunta 5** (OBJ-05). Quando a aluna abre a aba, então vê retorno × desvio-padrão diário das cartas acima de US$ 5 no primeiro dia e, ao selecionar um ponto, a imagem e o link da carta.

**RF-12 Desafio da carteira** (OBJ-06). Dado R$ 1.000, quando o cálculo roda, então as carteiras `selado`, `cesta_raras`, `propria`, `dolar` e `cdi` são avaliadas todo dia pelo valor de liquidação, em unidades inteiras, com PTAX de venda na compra e de compra na venda, taxa de venda como parâmetro e sem usar informação do futuro; o resultado vai para `gold_turma/carteira/`.

**RF-13 Descer até a origem** (OBJ-07). Dado um número do dashboard, quando a aluna abre a aba Origem, então vê as linhas do `fato_preco_diario` usadas e a `chave_raw` do arquivo bruto de cada uma.

**RF-14 Reprocessamento** (OBJ-01). Dado o bruto, quando a aluna roda `python -m src.reprocessar`, então silver e gold são apagadas e reconstruídas, e duas execuções sobre o mesmo período não duplicam linhas.

## Requisitos não funcionais

**RNF-01 Continuidade da série.** Dado erro 429/5xx ou timeout na fonte, quando o coletor chama, então repete com espera crescente (até 5 tentativas) e, se falhar, o dia fica como lacuna declarada no README, sem dado inventado.

**RNF-02 Segredos.** Nenhum segredo, inclusive a chave do RustFS da turma, aparece em arquivo versionado ou no histórico.

**RNF-03 Reprodutibilidade.** Dado um clone limpo, quando a pessoa segue o README, então a coleta chega até o dashboard e `pytest` passa.

**RNF-04 Compatibilidade com a turma.** A silver mantém nomes e tipos do contrato comum (`python -m src.contrato` confere), para que a gold dos colegas leia a partição.

**RNF-05 Testabilidade.** Testes de unidade rodam sem rede; os de integração usam VCR (TCGCSV) e Testcontainers (MinIO).

**RNF-06 Respeito à fonte.** Pausa de pelo menos 100 ms entre chamadas e uma coleta por dia.
