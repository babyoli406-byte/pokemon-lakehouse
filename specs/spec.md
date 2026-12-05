# Especificação
**Persona:** colecionador no Brasil que compra cartas e selados para guardar e quer saber onde o dinheiro rende mais.
**Objetivos de negócio:** comparar valorização em R$ (separando carta e dólar), selado vs cartas, coleções da turma, concentração de valor, risco x retorno, e a carteira de R$ 1.000 vs dólar e CDI.
**Requisitos:** coleta diária idempotente (TCGCSV, PTAX fechamento, CDI SGS 12); bruto imutável; silver Pydantic com quarentena; gold estrela (DuckDB); dashboard Streamlit; cinco carteiras (`selado`, `cesta_raras`, `propria`, `dolar`, `cdi`).
**Fora de escopo:** previsão de preço, recomendação de compra, PriceCharting.
