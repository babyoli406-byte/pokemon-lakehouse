# Rastreabilidade

Estados: **Executado** = a aluna rodou e viu o resultado em 05/12/2026; **Pendente** = tarefa de `specs/tasks.md` ainda não feita; **Escrito, não executado** = existe código/teste, mas o `pytest` ainda não foi rodado. Atualizar ao terminar cada tarefa.

| Requisito | Tarefa | Componente | Evidência | Estado |
|---|---|---|---|---|
| RF-01 Coleta diária | T-01, T-08 | `src/collect.py`, `coleta-diaria.yml` | coleta manual e execução do Actions (verde) | Executado |
| RF-02 Bruto imutável | T-02, T-12 | `src/lake.py` | teste de integração (T-19) | Pendente |
| RF-03 PTAX e CDI no bruto | T-03, T-11 | `src/collect.py` | arquivos em `raw/bcb_*` | Executado (formato original: pendente) |
| RF-04 Silver no contrato | T-04, T-17, T-18 | `src/models.py`, `src/silver.py` | log da silver (262 produtos, 0 quarentena) | Executado (contrato e testes: pendentes) |
| RF-05 Gold dimensional | T-05 | `src/gold.py` | gold rodou (57.106 linhas no fato) | Executado |
| RF-06 Conversão em R$ | T-05 | `SQL_CAMBIO` | teste de unidade do câmbio | Escrito, não executado |
| RF-07 Pergunta 1 | T-06 | `dashboard/app.py` aba 1 | captura de tela | Pendente (precisa de 2 dias) |
| RF-08 Pergunta 2 | T-06 | aba 2 | captura de tela | Pendente |
| RF-09 Pergunta 3 | T-06 | aba 3 | captura de tela | Pendente |
| RF-10 Pergunta 4 | T-06 | aba 4 | captura de tela | Pendente |
| RF-11 Pergunta 5 | T-06, T-15 | aba 5 | captura de tela | Pendente |
| RF-12 Desafio da carteira | T-07 | `src/carteira.py` | teste de unidade e `gold_turma/` | Escrito, não executado |
| RF-13 Descer até a origem | T-13, T-14 | gold e aba Origem | captura: linha → `chave_raw` | Pendente |
| RF-14 Reprocessamento | T-16 | `src/reprocessar.py` | log de 2 execuções | Pendente |
| RNF-01 Continuidade | T-10 | `src/collect.py` | teste de retry | Pendente |
| RNF-02 Segredos | T-00 | `.gitignore`, AGENTS.md | saída das buscas de segredo | Pendente (verificar) |
| RNF-03 Reprodutibilidade | T-22 | README | clone limpo + `pytest` | Pendente |
| RNF-04 Contrato | T-17 | `src/contrato.py` | saída do comando | Pendente |
| RNF-05 Testabilidade | T-18 a T-21 | `tests/` | `pytest` verde | Pendente |
| RNF-06 Respeito à fonte | T-01 | `src/collect.py` | pausa de 0,15 s e User-Agent no código | Executado |
