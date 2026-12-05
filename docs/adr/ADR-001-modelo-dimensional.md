# ADR-001 — Modelo dimensional

**Status:** aceito. **Atende:** RF-05, RF-07 a RF-11.

**Decisão:** esquema em estrela com dois fatos: `fato_preco_diario` (grão: produto × acabamento × dia) e `fato_cambio_diario` (grão: dia de calendário, com PTAX aplicada, `data_ptax` e CDI do dia). Dimensões: `dim_produto`, `dim_colecao`, `dim_data`, `dim_acabamento`.

**Por quê:** todas as perguntas são agregações do preço por produto, coleção e data; o câmbio fica em fato próprio para aplicar a regra da última cotação conhecida uma vez só.

**Consequências:** `market_price_brl` é calculado no fato; dias desde o lançamento são calculados na consulta. Cada linha traz `chave_raw` (ADR-003) para auditoria.
