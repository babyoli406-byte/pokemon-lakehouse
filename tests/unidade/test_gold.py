import duckdb
from src import gold


def _con():
    con = duckdb.connect()
    con.execute("create table dim_data as select d::date as data from generate_series(date '2026-10-09', date '2026-10-13', interval 1 day) t(d)")
    con.execute("create table silver_cambio as select * from (values (date '2026-10-09', 5.0, 5.1), (date '2026-10-13', 5.2, 5.3)) t(data, cotacao_compra, cotacao_venda)")
    con.execute("create table silver_cdi as select * from (values (date '2026-10-09', 0.05), (date '2026-10-13', 0.05)) t(data, taxa_dia)")
    con.execute(gold.SQL_CAMBIO)
    return con


def test_ptax_fim_de_semana_e_feriado_usam_dia_util_anterior():
    r = _con().execute("select data, data_ptax, cdi_dia from fato_cambio_diario order by data").fetchall()
    assert [str(x[1]) for x in r] == ["2026-10-09", "2026-10-09", "2026-10-09", "2026-10-09", "2026-10-13"]
    assert [float(x[2]) for x in r] == [0.05, 0.0, 0.0, 0.0, 0.05]  # sem juros em fim de semana e feriado


def test_nunca_usa_ptax_posterior_ao_dia():
    assert _con().execute("select count(*) from fato_cambio_diario where data_ptax > data").fetchone()[0] == 0


def test_fato_traz_chave_raw_e_nao_duplica():
    con = _con()
    linha = "(date '2026-10-10', 1, 23381, 'Normal', 10.0, 1.0, 2.0, 11.0, 'USD', 'tcgplayer', 'raw/a')"
    con.execute(f"create table silver_preco as select * from (values {linha}, {linha}) t(data, product_id, group_id, acabamento, market_price, low_price, mid_price, high_price, moeda, fonte, chave_raw)")
    con.execute(gold.SQL_FATO)
    r = con.execute("select count(*), any_value(chave_raw), any_value(market_price_brl) from fato_preco_diario").fetchone()
    assert r[0] == 1 and r[1] == "raw/a" and abs(float(r[2]) - 10.0 * 5.1) < 1e-9
