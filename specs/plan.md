# Plano técnico

Atende a `specs/spec.md`. Decisões em `docs/adr/`.

## Contexto (C4 nível 1)
```mermaid
C4Context
  title Pipeline Pokémon TCG: contexto
  Person(colecionador, "Colecionador", "Decide o que comprar e guardar")
  System(pipeline, "Pipeline e dashboard", "Coleta, guarda, modela e mostra preços em reais")
  System_Ext(tcgcsv, "TCGCSV", "Preços e produtos do TCGplayer, 1 atualização por dia")
  System_Ext(bcb, "Banco Central", "PTAX (Olinda) e CDI (SGS 12)")
  System_Ext(lake, "RustFS da turma", "Data lake compatível com S3 (bucket tcg)")
  Rel(pipeline, tcgcsv, "lê preços", "HTTPS")
  Rel(pipeline, bcb, "lê PTAX e CDI", "HTTPS")
  Rel(pipeline, lake, "grava raw/silver/gold", "S3")
  Rel(colecionador, pipeline, "consulta dashboard")
```

## Contêineres (C4 nível 2)
```mermaid
C4Container
  title Pipeline Pokémon TCG: contêineres
  Person(colecionador, "Colecionador")
  System_Boundary(sis, "Repositório pokemon-lakehouse") {
    Container(coletor, "Coletor", "Python, GitHub Actions", "Diário, idempotente, com retry")
    Container(silver, "Silver", "Python, Pydantic, Parquet", "Contrato comum da turma, quarentena")
    Container(gold, "Gold", "DuckDB", "Estrela: fatos de preço e câmbio, dimensões")
    Container(cart, "Carteira", "Python, pandas", "Cinco carteiras, gold_turma")
    Container(dash, "Dashboard", "Streamlit, Plotly", "P1 a P5, Desafio, Origem")
  }
  System_Ext(lake, "RustFS", "bucket tcg")
  System_Ext(fontes, "TCGCSV e Banco Central")
  Rel(coletor, fontes, "HTTPS")
  Rel(coletor, lake, "raw/")
  Rel(silver, lake, "lê raw/, grava silver/")
  Rel(gold, lake, "lê silver/ de todas as coleções")
  Rel(cart, lake, "grava gold_turma/")
  Rel(dash, gold, "lê")
  Rel(colecionador, dash, "usa")
```

## Fluxo de dados
`fontes → raw (JSON original) → silver (Parquet, validado) → gold (DuckDB, estrela) → carteira / dashboard`. Silver e gold são sempre reconstruíveis a partir do raw (`python -m src.reprocessar`).

## Escolhas
- Idempotência por existência da chave do dia no raw (ADR-003).
- Câmbio pela última cotação conhecida via `ASOF JOIN` (ADR-005).
- Modelo em estrela com dois fatos (ADR-001) e regras da carteira registradas (ADR-002).
- Sem streaming: a fonte atualiza uma vez por dia (ADR-004).

## Ordem de trabalho
Especificação e documentos (T-00), depois correções de coleta e bruto (T-10 a T-12), rastreabilidade ao bruto (T-13, T-14), dashboard e reprocessamento (T-15 a T-17), testes (T-18 a T-21) e fechamento da documentação (T-22).
