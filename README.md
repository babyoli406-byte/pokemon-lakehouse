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
streamlit run dashboard/app.py
pytest
```
Coleta agendada: GitHub Actions (`.github/workflows/coleta-diaria.yml`) com secrets `S3_ENDPOINT`, `S3_ACCESS_KEY`, `S3_SECRET_KEY`, `GROUP_ID`, `RESPONSAVEL`.

## Lacunas de coleta
<registrar aqui qualquer dia sem coleta e o motivo>

## Limites do dado
`market_price` é preço de vendas recentes nos EUA, sem condição, frete ou taxas; PTAX não é o câmbio real do cartão. Série curta: descreve o período, não prevê preço.
