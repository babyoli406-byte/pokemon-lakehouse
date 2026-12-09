# Validação ATAM

Avaliação do pipeline contra os requisitos de `specs/spec.md`. Campos com **[preencher]** dependem de evidência que a aluna ainda deve gerar e anexar em `docs/evidencias/`.

## Árvore de utilidade
| Atributo | Refinamento | Cenário | Importância | Dificuldade |
|---|---|---|---|---|
| Confiabilidade | Continuidade da série | C-01 | Alta | Média |
| Integridade | Bruto imutável e rastreável | C-02 | Alta | Baixa |
| Interoperabilidade | Contrato comum da silver | C-03 | Alta | Média |
| Corretude | Câmbio sem informação futura | C-04 | Alta | Baixa |
| Testabilidade | Reprocessar sem duplicar | C-05 | Média | Média |
| Segurança | Segredos fora do Git | C-06 | Alta | Baixa |

## Cenários (fonte, estímulo, artefato, ambiente, resposta, medida)
**C-01** Fonte: TCGCSV. Estímulo: responde 503 ou excede o tempo. Artefato: coletor. Ambiente: execução diária do Actions. Resposta: até 5 tentativas com espera crescente; se falhar, o dia vira lacuna declarada no README. Medida: dias coletados / dias do período. Evidência: Actions coleta-diaria #1 a #4, todas verdes; `ls_raw.txt` mostra os dias 04, 05 e 06/12/2026 no bruto (3 de 3). Retry em `src/collect.py` (T-10), com 3 testes em `tests/unidade/test_retry.py` aprovados em `pytest.txt` e no clone limpo (`CLONE_LIMPO.png`): repete com espera crescente, desiste depois das tentativas e não repete erro 404.

**C-02** Fonte: o próprio coletor. Estímulo: tenta gravar de novo a chave de um dia. Artefato: gravador do raw. Ambiente: bucket com dia já gravado. Resposta: recusa e mantém o original. Medida: 0 objetos alterados. Evidência: [preencher: teste de integração].

**C-03** Fonte: aluno colega. Estímulo: a gold lê `silver/*` de todas as coleções. Artefato: silver. Ambiente: bucket da turma. Resposta: tipos e nomes iguais ao contrato. Medida: 0 divergências em `python -m src.contrato`. Evidência: [preencher: saída do comando].

**C-04** Fonte: dashboard. Estímulo: converte um preço de sábado. Artefato: `fato_cambio_diario`. Ambiente: fim de semana. Resposta: usa a PTAX da sexta. Medida: `data_ptax <= data` em 100% das linhas. Evidência: teste de unidade do câmbio [preencher: resultado do pytest].

**C-05** Fonte: aluna. Estímulo: roda `reprocessar` duas vezes. Artefato: silver e gold. Ambiente: mesmo bruto. Resposta: mesmo resultado. Medida: contagens e saídas idênticas. Evidência: `reprocessar_1.txt` e `reprocessar_2.txt` registram as mesmas contagens (silver: 262 produtos, 5 dias de PTAX, 9 de CDI, 0 em quarentena; gold: 77.148 linhas em `fato_preco_diario`, 38 em `fato_cambio_diario`, 3.304 produtos e 11 coleções) e `reprocessar_comparacao.txt` diz "FC: nenhuma diferença encontrada". Limite: a credencial da turma não tem permissão para apagar (AccessDenied), então os arquivos da silver são sobrescritos nas mesmas chaves, e não apagados; a gold é reconstruída a partir da silver.

**C-06** Fonte: auditor. Estímulo: busca segredos no repositório e no histórico. Artefato: repositório. Ambiente: GitHub. Resposta: nenhum segredo encontrado. Medida: 0 ocorrências. Evidência: [preencher: saída das buscas da seção 12 do material].

## Riscos
- **R-01** Série curta (coleta desde 04/12/2026): conclusões descrevem o período, não preveem preço.
- **R-02** Dependência única do TCGCSV: se parar, a série para (mitigação: lacuna declarada).
- **R-03** `market_price` não é preço realizável de venda (sem frete, sem taxa de plataforma, mercado dos EUA).
- **R-04** Senha única da turma no RustFS: quem a tem pode escrever em qualquer prefixo (mitigação: o coletor só escreve em `group_id=23381`).
- **R-05** Agendamento do Actions pode atrasar; o dia de coleta é definido pela data do TCGCSV, não pela hora do job.
- **R-06** Unidades inteiras deixam dinheiro em caixa na `cesta_raras` (cartas mais caras que R$ 100).

## Pontos de sensibilidade
Taxa de venda (0% × 15%) pode inverter a comparação com o CDI; a escolha do selado (nome mais curto contendo "Booster Box") muda o resultado da carteira `selado`; preços carregados (último valor observado) afetam a avaliação em dias sem preço.

## Trade-offs
Lote diário × tempo real (ADR-004): simplicidade e custo contra latência irrelevante para a persona. Raw original × conveniência (ADR-003): mais trabalho na silver para manter a prova intacta. Estrela com dois fatos × um fato só (ADR-001): câmbio isolado simplifica a regra do `ASOF`.

## Decisões registradas
ADR-001 a ADR-005 em `docs/adr/`.
