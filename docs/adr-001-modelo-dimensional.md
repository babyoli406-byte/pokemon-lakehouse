# ADR-001 — Modelo dimensional
Estrela com `fato_preco_diario` (grão: produto × acabamento × dia) e `fato_cambio_diario` (dia de calendário, PTAX por ASOF + CDI com 0 em dia sem taxa). Dimensões: produto, coleção, data, acabamento. Atende às perguntas 1–5: cada uma é uma agregação do fato por produto/coleção/data. Dias desde o lançamento são calculados na consulta.
