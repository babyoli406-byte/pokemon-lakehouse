import duckdb
import pandas as pd
from src import carteira as cart
from src import gold


def test_ptax_fim_de_semana_e_feriado_usam_dia_util_anterior():
    con = duckdb.connect()
    con.execute("create table dim_data as select d::date as data from generate_series(date '2026-10-09', date '2026-10-13', interval 1 day) t(d)")
    con.execute("create table silver_cambio as select * from (values (date '2026-10-09', 5.0, 5.1), (date '2026-10-13', 5.2, 5.3)) t(data, cotacao_compra, cotacao_venda)")
    con.execute("create table silver_cdi as select * from (values (date '2026-10-09', 0.05), (date '2026-10-13', 0.05)) t(data, taxa_dia)")
    con.execute(gold.SQL_CAMBIO)
    r = con.execute("select data, data_ptax, cdi_dia from fato_cambio_diario order by data").fetchall()
    assert [str(x[1]) for x in r] == ["2026-10-09", "2026-10-09", "2026-10-09", "2026-10-09", "2026-10-13"]
    assert [x[2] for x in r] == [0.05, 0, 0, 0, 0.05]  # sem juros em fim de semana/feriado


def _dados(dias_extra=False):
    datas = pd.to_datetime(["2026-10-09", "2026-10-13"] + (["2026-10-14"] if dias_extra else []))
    linhas = []
    for d in datas:
        linhas += [(d, 1, "Normal", 100.0 if d == datas[0] else 150.0, "Box", "selado", None),
                   (d, 2, "Holofoil", 30.0 if d == datas[0] else 33.0, "Carta A", "carta", "Ultra Rare")]
    precos = pd.DataFrame(linhas, columns=["data", "product_id", "acabamento", "market_price", "nome",
                                           "tipo_produto", "raridade"])
    cambio = pd.DataFrame({"data": pd.date_range("2026-10-09", periods=len(datas) + 4),
                           "cotacao_compra": 5.0, "cotacao_venda": 5.0, "cdi_dia": 0.05})
    return precos, cambio


def test_composicao_nao_muda_com_dias_posteriores():
    p1, c1 = _dados()
    p2, c2 = _dados(dias_extra=True)
    a = cart.montar(p1[p1["data"] == p1["data"].min()].assign(item=lambda d: d.product_id.astype(str) + "|" + d.acabamento, custo_unit=lambda d: d.market_price * 5.0))
    b = cart.montar(p2[p2["data"] == p2["data"].min()].assign(item=lambda d: d.product_id.astype(str) + "|" + d.acabamento, custo_unit=lambda d: d.market_price * 5.0))
    assert a == b


def test_cdi_e_dolar_valor_inicial_1000():
    p, c = _dados()
    df = cart.calcular(p, c, 0.15, 1)
    ini = df[df["data"] == df["data"].min()].set_index("carteira")["valor_brl"]
    assert abs(ini["cdi"] - 1000) < 1e-9 and abs(ini["dolar"] - 1000) < 1e-9
