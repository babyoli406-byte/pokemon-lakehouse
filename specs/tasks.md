# Tarefas

Cada commit cita a tarefa e o requisito: `tipo(T-xx): descrição [RF-yy]`.

**Nota de ordem (honestidade):** as tarefas T-01 a T-09 foram implementadas no commit inicial (`pipeline inicial`, 05/12/2026), **antes** de este spec, o plano e esta lista existirem. As tarefas T-10 e T-11 (retry e PTAX no formato original) também foram commitadas **antes** deste pacote de documentos, por urgência: a coleta automática das 20h de 05/12/2026 ia gravar a PTAX no formato errado, e o raw é imutável. Estes documentos foram escritos depois, e o `git log` mostra essa ordem. A partir de T-12 a ordem é spec → tarefa → código → teste.

Evidências em `docs/evidencias/`; a ligação entre requisitos e evidências está em `docs/rastreabilidade.md`. Estado atualizado em 08/12/2026.

| Tarefa | Descrição | Requisito | Estado |
|---|---|---|---|
| T-00 | Persona, objetivos, spec, plano, tarefas, ATAM, ADRs, AGENTS | todos | feito |
| T-01 | Coletor TCGCSV (produtos e preços) | RF-01 | feito; executado no Actions (coleta-diaria #1 a #4) |
| T-02 | Gravador do raw (verifica existência da chave) | RF-02 | feito; completado em T-12 |
| T-03 | Coleta de PTAX e CDI | RF-03 | feito; formato original em T-11 |
| T-04 | Modelos Pydantic e silver | RF-04 | feito; silver rodou (262 produtos, 0 em quarentena) |
| T-05 | Gold em estrela, conversão com ASOF | RF-05, RF-06 | feito; `chave_raw` em T-13 |
| T-06 | Dashboard P1 a P5 | RF-07 a RF-11 | feito; capturas em `docs/evidencias/`; ajuste de P5 em T-15 |
| T-07 | Cinco carteiras e métricas | RF-12 | feito; `DESAFIOS.png` e `PLACAR.png` |
| T-08 | Agendamento no GitHub Actions | RF-01 | feito; `cron` 20h de Brasília, com atrasos do GitHub (ATAM R-05) |
| T-09 | Testes unitários iniciais (câmbio, carteira) | RF-06, RF-12 | feito; executados (`pytest.txt`) |
| T-10 | Retry com espera crescente no coletor | RNF-01 | feito (commit fix(T-10,T-11), antes do spec); `tests/unidade/test_retry.py` (3 testes) aprovados em `pytest.txt` |
| T-11 | PTAX no formato original; silver lê os dois formatos | RF-03 | feito (mesmo commit); `ls_raw.txt` mostra os arquivos da PTAX no bruto |
| T-12 | Gravador recusa sobrescrita | RF-02 | feito; Actions coleta-diaria #3 não regravou o dia existente |
| T-13 | `chave_raw` no `fato_preco_diario` | RF-13 | feito; `ORIGEM.png` |
| T-14 | Aba "Origem" no dashboard | RF-13 | feito; `ORIGEM.png` |
| T-15 | P5: seleção de ponto mostra imagem e link | RF-11 | feito; `RISCO_E_RETORNO.png` (o clique no ponto não foi capturado em print) |
| T-16 | Comando `reprocessar` sem duplicação | RF-14 | feito; `reprocessar_1.txt`, `reprocessar_2.txt` e `reprocessar_comparacao.txt` (a silver é sobrescrita, e não apagada: a credencial não tem `DeleteObject`) |
| T-17 | Conferência do contrato da silver | RNF-04 | feito; `contrato.txt` (CONTRATO OK) |
| T-18 | Testes de unidade: modelos e parsers | RF-04 | feito; `pytest.txt` (20 passaram) |
| T-19 | Teste de integração com Testcontainers (MinIO) | RF-02 | escrito, não executado (2 testes pulados: sem Docker no computador da aluna); execução no Codespace pendente |
| T-20 | Teste com VCR para o TCGCSV | RNF-05 | feito; passou em `pytest.txt` |
| T-21 | CI rodando os testes de unidade | RNF-05 | feito; Actions `ci` verde |
| T-22 | README, evidências, ATAM e rastreabilidade finais | RNF-03 | quase concluído: evidências, ATAM, rastreabilidade, lacunas no README e clone limpo (`CLONE_LIMPO.png`) feitos; falta a entrega do link |
