# Rastreabilidade
| Requisito | Código | Teste |
|---|---|---|
| Coleta idempotente | `src/collect.py`, `lake.write_once` | (adicionar teste de integração) |
| Contrato silver + quarentena | `src/models.py`, `src/silver.py` | (adicionar teste dos modelos) |
| PTAX última cotação conhecida | `src/gold.py: SQL_CAMBIO` | `tests/test_regras.py::test_ptax_*` |
| Sem informação do futuro na carteira | `src/carteira.py: montar` | `tests/test_regras.py::test_composicao_*` |
| Perguntas 1–5 | `dashboard/app.py` abas 1–5 | validação visual |
| Desafio | `src/carteira.py`, aba "Desafio" | `tests/test_regras.py::test_cdi_*` |
