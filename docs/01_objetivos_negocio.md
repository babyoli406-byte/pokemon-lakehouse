# Objetivos de negócio

Números sem fonte estão marcados como **hipótese**.

| ID | Objetivo | Pergunta do dashboard | Métrica de sucesso |
|---|---|---|---|
| OBJ-01 | Ter uma série diária contínua e íntegra dos preços da coleção | base de todas | dias com coleta / dias do período (meta: 100%; lacunas declaradas) |
| OBJ-02 | Saber quais cartas mais subiram e caíram em reais, separando carta e câmbio | P1 | decomposição soma exatamente a variação em R$ |
| OBJ-03 | Comparar selado com cartas raras | P2 | índice base 100 das duas séries na mesma tela |
| OBJ-04 | Comparar a coleção com a turma e com o dólar | P3 | índice base 100 de todas as coleções e da PTAX |
| OBJ-05 | Entender concentração de valor e risco × retorno | P4, P5 | participação por raridade; nº de cartas que somam 80% do valor; retorno e desvio-padrão diário |
| OBJ-06 | Verificar se R$ 1.000 em cartas e selados ganham do dólar e do CDI | Desafio | retorno acumulado e perda máxima das cinco carteiras, com e sem taxa de venda |
| OBJ-07 | Poder auditar qualquer número até o arquivo bruto | todas | cada linha do fato traz `chave_raw` (hipótese: o professor sorteia um número e pede a origem) |

**Restrições:** preços em dólar de venda no TCGplayer, sem frete, impostos ou taxa de plataforma; série curta (a coleta começou em 04/12/2026), então o resultado descreve o período e não prevê preço.
