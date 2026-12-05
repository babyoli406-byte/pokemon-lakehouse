# Histórico de prompts

Registro do que realmente foi pedido, em ordem. Ferramenta: Claude (chat). Datas de 05/12/2026.

| # | Prompt (resumo fiel) | Resultado |
|---|---|---|
| 1 | Colei o enunciado do projeto e pedi: "faça para mim este trabalho". | Primeira versão do pipeline (coleta, silver, gold, dashboard, carteira), escrita **antes** de existir spec, plano e tarefas. |
| 2 | Enviei as páginas do projeto e da entrega e pedi para escolher uma coleção que ninguém tivesse pego. | Reescrita para o formato do professor (bucket `tcg`, contrato da silver). O `--livres` mostrou as coleções livres e escolhi TEF (23381). |
| 3 | Pedi passo a passo para instalar Python, Git, subir ao GitHub e configurar os secrets. | Coleta automática no Actions funcionando. |
| 4 | Pedi para conferir se tudo estava conforme as três páginas do professor (entrega, material, slides). | Auditoria que apontou lacunas (spec, plano, tarefas, ATAM, retry, `chave_raw`, testes). |
| 5 | "vamos fazer todos" os pontos da auditoria. | Pacote de documentos e correções de código. |
| 6 | Pedi para corrigir antes das 20h. | Código de retry e PTAX original enviado (commit `fix(T-10,T-11)`) **antes** dos documentos, por causa do horário da coleta; os documentos foram enviados depois. |

**Nota:** a especificação, o plano, as tarefas e o ATAM foram escritos depois da primeira implementação e depois do commit `fix(T-10,T-11)`. Prompts futuros devem ser adicionados aqui à medida que forem usados, com o resultado e o que foi revisado.
