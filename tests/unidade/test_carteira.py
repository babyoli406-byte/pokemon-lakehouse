import pandas as pd
from src import carteira as cart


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


def _p0(p):
    p0 = p[p["data"] == p["data"].min()].copy()
    p0["item"] = p0.product_id.astype(str) + "|" + p0.acabamento
    p0["custo_unit"] = p0.market_price * 5.0
    return p0


def test_composicao_nao_muda_com_dias_posteriores():
    p1, _ = _dados()
    p2, _ = _dados(dias_extra=True)
    assert cart.montar(_p0(p1)) == cart.montar(_p0(p2))


def test_cdi_e_dolar_comecam_em_1000():
    p, c = _dados()
    df = cart.calcular(p, c, 0.15, 1)
    ini = df[df["data"] == df["data"].min()].set_index("carteira")["valor_brl"]
    assert abs(ini["cdi"] - 1000) < 1e-9 and abs(ini["dolar"] - 1000) < 1e-9


def test_taxa_de_venda_reduz_o_valor_das_carteiras_de_ativos():
    p, c = _dados()
    com = cart.calcular(p, c, 0.15, 1)
    sem = cart.calcular(p, c, 0.0, 1)
    fim = lambda d: d[d["data"] == d["data"].max()].set_index("carteira")["valor_brl"]
    assert fim(com)["cesta_raras"] <= fim(sem)["cesta_raras"]
