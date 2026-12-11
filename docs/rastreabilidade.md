# Rastreabilidade

Estados: **Executado** = a aluna rodou e viu o resultado (05/12 a 08/12/2026); **Escrito, não executado** = existe código/teste, mas ainda não rodou; **Pendente** = tarefa de `specs/tasks.md` ainda não feita. Evidências em `docs/evidencias/`. Atualizar ao terminar cada tarefa.

| Requisito | Tarefa | Componente | Evidência | Estado |
|---|---|---|---|---|
| RF-01 Coleta diária | T-01, T-08 | `src/collect.py`, `coleta-diaria.yml` | Actions: coleta-diaria #1 a #4 (verdes); `ls_raw.txt` (dias 04, 05 e 06/12) | Executado |
| RF-02 Bruto imutável | T-02, T-12, T-19 | `src/lake.py` | Actions coleta-diaria #3 (https://github.com/babyoli406-byte/pokemon-lakehouse/actions/runs/47604494620): "0 objeto(s) novo(s) gravado(s); o restante já existia"; `pytest.txt` (2 testes de integração pulados: sem Docker) | Executado no Actions; teste de integração (T-19): escrito, não executado |
| RF-03 PTAX e CDI no bruto | T-03, T-11 | `src/collect.py` | `ls_raw.txt` (`raw/bcb_ptax/` e `raw/bcb_cdi/`, 04 a 06/12); a silver leu 5 dias de PTAX e 9 de CDI (log do Actions #4) | Executado |
| RF-04 Silver no contrato | T-04, T-17, T-18 | `src/models.py`, `src/silver.py` | log da silver no Actions #4 (262 produtos, 0 em quarentena); `contrato.txt` (CONTRATO OK); `pytest.txt` | Executado |
| RF-05 Gold dimensional | T-05 | `src/gold.py` | `reprocessar_1.txt` (gold reconstruída) | Executado |
| RF-06 Conversão em R$ | T-05 | `SQL_CAMBIO` | `pytest.txt` (testes de fim de semana/feriado e de nunca usar PTAX posterior); `ORIGEM.png` (`data_ptax` 04/12 para preço de 06/12) | Executado |
| RF-07 Pergunta 1 | T-06 | `dashboard/app.py` aba 1 | `ATIVOS.png`, `DESVALORIZADAS.png` (04 a 06/12, 3 dias com preço) | Executado (efeito câmbio 0%: o período cobre sexta a domingo, sem nova PTAX) |
| RF-08 Pergunta 2 | T-06 | aba 2 | `SELADO_VS_CARTAS.png` | Executado |
| RF-09 Pergunta 3 | T-06 | aba 3 | `TURMA.png` | Executado |
| RF-10 Pergunta 4 | T-06 | aba 4 | `CONCENTRACAO.png` | Executado |
| RF-11 Pergunta 5 | T-06, T-15 | aba 5 | `RISCO_E_RETORNO.png` (gráfico e tabela com imagem e link) | Executado (o clique no ponto não foi capturado em print) |
| RF-12 Desafio da carteira | T-07 | `src/carteira.py` | `DESAFIOS.png`, `PLACAR.png`; `pytest.txt` (testes de carteira) | Executado (série de 3 dias: retornos próximos de zero) |
| RF-13 Descer até a origem | T-13, T-14 | gold e aba Origem | `ORIGEM.png` (linha → `chave_raw`, `group_id=23381`); `pytest.txt` (chave_raw não duplica) | Executado |
| RF-14 Reprocessamento | T-16 | `src/reprocessar.py` | `reprocessar_1.txt`, `reprocessar_2.txt`, `reprocessar_comparacao.txt` (nenhuma diferença; mesmas contagens) | Executado (a silver é sobrescrita, e não apagada: a credencial não tem `DeleteObject`) |
| RNF-01 Continuidade | T-10 | `src/collect.py`, README | retry no código; seção "Lacunas de coleta e limites conhecidos" no README; `ls_raw.txt` (3 de 3 dias coletados) | Executado (sem teste automatizado dedicado ao retry) |
| RNF-02 Segredos | T-00 | `.gitignore`, AGENTS.md | `segredos.txt`; `${{ secrets.* }}` em `coleta-diaria.yml`; sem commits do `.env` no histórico (github.com/babyoli406-byte/pokemon-lakehouse/commits/main/.env) | Executado |
| RNF-03 Reprodutibilidade | T-22 | README | `CLONE_LIMPO.png`: clone do GitHub em pasta nova, instalação das dependências e `pytest` (20 aprovados, 2 pulados) | Parcial: instalação e testes executados em clone limpo; a coleta até o dashboard exige o `.env` da turma e não foi refeita no clone |
| RNF-04 Contrato | T-17 | `src/contrato.py` | `contrato.txt` | Executado |
| RNF-05 Testabilidade | T-18 a T-21 | `tests/`, CI | `pytest.txt`: 20 passaram, 2 pulados; CI verde (Actions `ci`) | Parcial: unidade e VCR executados; Testcontainers escrito, não executado (sem Docker) |
| RNF-06 Respeito à fonte | T-01 | `src/collect.py` | pausa de 0,15 s e User-Agent no código | Executado |

Ajustes do dashboard: commit `a0a434a` (T-06) troca `use_container_width` por `width`; commit `e08695c` (T-06) exige `streamlit>=1.50`.
