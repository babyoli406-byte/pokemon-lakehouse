# Cartas Pokémon como ativo de coleção
Aluna: Ana Beatriz De Oliveira Pinto · RA 10775917 · MBA Mackenzie, Data Collection and Storage

**Coleção escolhida:** TEF, SV05: Temporal Forces, groupId 23381

## Fluxo
TCGCSV + PTAX + CDI → `tcg/raw/` (imutável) → `tcg/silver/` (Parquet, Pydantic) → gold DuckDB (estrela) → Streamlit.

## Rodar do zero
```bash
pip install -r requirements.txt
cp .env.example .env            # preencha S3_SECRET_KEY e GROUP_ID
python -m src.collect --livres  # confira se a coleção está livre
python -m src.collect           # coleta do dia (idempotente)
python -m src.silver            # silver da sua coleção
python -m src.gold              # gold sobre a silver de todas as coleções
python -m src.carteira          # resultado do desafio -> tcg/gold_turma/carteira/
python -m src.reprocessar       # apaga silver e gold derivadas e reconstrói do raw
python -m src.contrato          # confere nomes e tipos da silver contra o contrato
python -m src.collect --listar  # arquivos do raw da sua coleção
streamlit run dashboard/app.py
pytest
```
Coleta agendada: GitHub Actions (`.github/workflows/coleta-diaria.yml`) com secrets `S3_ENDPOINT`, `S3_ACCESS_KEY`, `S3_SECRET_KEY`, `GROUP_ID`, `RESPONSAVEL`.

## Lacunas de coleta
Nenhuma até o momento. Registrar aqui qualquer dia sem coleta e o motivo.

**Nota sobre o raw de 04/12/2026:** nesse dia a PTAX foi gravada dentro de um envelope próprio (`consultas`). O raw é imutável, então o arquivo foi mantido; a silver lê os dois formatos (ver `docs/adr/ADR-003-bruto-original-e-idempotencia.md`).

## Limites do dado
`market_price` é preço de vendas recentes nos EUA, sem condição, frete ou taxas; PTAX não é o câmbio real do cartão. Série curta: descreve o período, não prevê preço.
## Lacunas de coleta e limites conhecidos

**Coleta.** A coleta roda no GitHub Actions (`.github/workflows/coleta-diaria.yml`), agendada para 20h de Brasília (`cron: 0 23 * * *`), depois da atualização do TCGCSV. O GitHub pode atrasar execuções agendadas: as de 06/12 e 07/12/2026 rodaram por volta de 00h45 do dia seguinte. O arquivo bruto fica na partição do dia dos preços (`data=AAAA-MM-DD`), e não na do horário do job, então o atraso não cria lacuna.

**Lacunas.** A série começa em 04/12/2026. Até 09/12/2026 não há dia sem dado: `docs/evidencias/ls_raw_10-12.txt` lista os dias 04 a 09 de dezembro para preços, produtos, PTAX e CDI (o `ls_raw.txt` original cobre 04 a 06/12). Se algum dia faltar no bruto, ele será registrado na tabela abaixo e **não** será preenchido com dado inventado (RNF-01). Em falha da fonte (429, 5xx ou tempo esgotado), o coletor repete até 5 vezes com espera crescente.

| Dia | Situação |
|---|---|
| 04/12/2026 | coletado |
| 05/12/2026 | coletado |
| 06/12/2026 | coletado |
| 07/12/2026 | coletado |
| 08/12/2026 | coletado |
| 09/12/2026 | coletado |

**Limites conhecidos.**
- Série curta: poucos dias com preço (6 dias, de 04 a 09/12/2026). Nos prints de 06/12 o efeito câmbio aparece como 0%, porque 04 a 06/12 vai de sexta a domingo, sem nova PTAX; com os dias úteis de 07 a 09/12 ele passa a ser diferente de zero. Os retornos das carteiras seguem baixos.
- A credencial da turma não tem permissão de `DeleteObject`: o `reprocessar` sobrescreve os arquivos da silver nas mesmas chaves em vez de apagá-los, e o bruto não pode ser removido.
- Os 2 testes de integração com Testcontainers (MinIO) ficam pulados onde não há Docker (`docs/evidencias/pytest.txt`); os testes de unidade e o de VCR rodam sem rede.
- Evidências de execução e ligação com os requisitos: `docs/evidencias/` e `docs/rastreabilidade.md`.


## Atualização de 12/12/2026
A coleta seguiu diária. O bruto tem agora 6 dias seguidos (04 a 09/12/2026), sem lacuna, para preços, produtos, PTAX e CDI (`docs/evidencias/ls_raw_10-12.txt`). A gold foi reconstruída até 09/12 (87.921 linhas em `fato_preco_diario`) e a pergunta 1 foi corrigida para listar só cartas, sem selados (commit `fix(T-06)`, RF-07). Prints novos em `docs/evidencias/`: `ATIVOS_10-12.png.png` e `ATIVOS_10-12.png (2).png` (pergunta 1: tabelas de mais valorizadas e mais desvalorizadas, com efeito câmbio diferente de zero) e `RISCO_E_RETORNO_CLIQUE.png.png` (pergunta 5, com a seleção de um ponto; ele supre a ressalva "clique não capturado" que aparece em `docs/rastreabilidade.md`, `specs/tasks.md` e `docs/pendencias_aula08.md`). Os nomes com `.png.png` e `(2)` vêm do upload pelo site do GitHub. Os demais prints são de 06/12/2026 (3 dias com preço) ou de 09/12/2026 (`DESAFIO.png`, `DESAFIO 2.png`, `RISO E RETORNO 2.png`).
