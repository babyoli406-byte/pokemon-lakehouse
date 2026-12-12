# Histórico de prompts

Registro do que realmente foi pedido, em ordem. Ferramenta: Claude (chat). Datas de 05/12 a 12/12/2026.

| # | Prompt (resumo fiel) | Resultado |
|---|---|---|
| 1 | Colei o enunciado do projeto e pedi: "faça para mim este trabalho". | Primeira versão do pipeline (coleta, silver, gold, dashboard, carteira), escrita **antes** de existir spec, plano e tarefas. |
| 2 | Enviei as páginas do projeto e da entrega e pedi para escolher uma coleção que ninguém tivesse pego. | Reescrita para o formato do professor (bucket `tcg`, contrato da silver). O `--livres` mostrou as coleções livres e escolhi TEF (23381). |
| 3 | Pedi passo a passo para instalar Python, Git, subir ao GitHub e configurar os secrets. | Coleta automática no Actions funcionando. |
| 4 | Pedi para conferir se tudo estava conforme as três páginas do professor (entrega, material, slides). | Auditoria que apontou lacunas (spec, plano, tarefas, ATAM, retry, `chave_raw`, testes). |
| 5 | "vamos fazer todos" os pontos da auditoria. | Pacote de documentos e correções de código. |
| 6 | Pedi para corrigir antes das 20h. | Código de retry e PTAX original enviado (commit `fix(T-10,T-11)`) **antes** dos documentos, por causa do horário da coleta; os documentos foram enviados depois. |
| 7 | (06/12) Pedi ajuda para corrigir o aviso de `use_container_width` no dashboard, com passo a passo no PowerShell. | `app.py` e `requirements.txt` atualizados (`streamlit>=1.50`), CI verde (commits `a0a434a` e `e08695c`). |
| 8 | (07 e 08/12) Pedi para gerar as evidências (pytest, contrato, reprocessar duas vezes, ls_raw, segredos) e os prints do dashboard. | Arquivos em `docs/evidencias/`. Refiz os prints porque a tradução automática do navegador alterou os textos do dashboard. |
| 9 | (08/12) Colei `rastreabilidade.md`, `atam.md`, `tasks.md` e `pendencias_aula08.md` e pedi para preenchê-los com as evidências. | Documentos atualizados só com o que tinha evidência; o que não foi feito ficou declarado (Testcontainers sem Docker). |
| 10 | (08 e 09/12) Pedi o teste de clone limpo e mandei o resultado. | `CLONE_LIMPO.png` (20 aprovados, 2 pulados). O resultado mostrou `test_retry.py`; corrigi os documentos que diziam que não havia teste de retry (erro da primeira versão do ATAM). |
| 11 | (10/12) Pedi para conferir tudo o que o professor pediu e disse "vamos fazer tudo para corrigir". | Gold reconstruída até 09/12 (87.921 linhas), `ls_raw_10-12.txt` e prints novos. |
| 12 | (12/12) Mandei os prints da aba 1; apareceram selados na lista de valorizadas. | Corrigi a pergunta 1 (filtro `tipo_produto = 'carta'`, commit `fix(T-06)`), refiz os prints e atualizei o README. |

**Nota:** a especificação, o plano, as tarefas e o ATAM foram escritos depois da primeira implementação e depois do commit `fix(T-10,T-11)`. Prompts futuros devem ser adicionados aqui à medida que forem usados, com o resultado e o que foi revisado.
