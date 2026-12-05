"""Desafio R$ 1.000: cinco carteiras avaliadas todo dia pelo valor de liquidação."""
import io
import math
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from . import config as C

ORC = 1000.0


def carregar(con, gid):
    precos = con.execute("""
        select f.data, f.product_id, f.acabamento, f.market_price, p.nome, p.tipo_produto, p.raridade
        from fato_preco_diario f join dim_produto p on p.product_id = f.product_id
        where f.group_id = ?""", [gid]).df()
    cambio = con.execute("select data, cotacao_compra, cotacao_venda, cdi_dia from fato_cambio_diario").df()
    return precos, cambio


def _comprar(itens, orc):
    units, gasto = {}, 0.0
    for r in itens.itertuples():
        n = int(orc // r.custo_unit)  # unidades inteiras; a sobra fica em caixa
        if n > 0:
            units[r.item] = n
            gasto += n * r.custo_unit
    return units, gasto


def _selado(p0):
    s = p0[p0["tipo_produto"] == "selado"]
    bb = s[s["nome"].str.contains("Booster Box", case=False) & ~s["nome"].str.contains("Case|Display", case=False)]
    if bb.empty:
        bb = s.nlargest(1, "market_price")
    bb = bb.assign(n=bb["nome"].str.len()).sort_values(["n", "market_price"]).head(1)
    return _comprar(bb, ORC)


def montar(p0):
    """Composição usando SÓ preços do primeiro dia (sem informação do futuro)."""
    cartas = p0[(p0["tipo_produto"] == "carta") & (p0["raridade"] != "Code Card")]
    cesta = cartas.nlargest(10, "market_price")
    propria = cartas[cartas["raridade"].isin(C.RARAS) & (cartas["custo_unit"] <= 100)].nlargest(10, "custo_unit")
    return {"selado": _selado(p0), "cesta_raras": _comprar(cesta, 100.0), "propria": _comprar(propria, 100.0)}


def calcular(precos, cambio, taxa, gid):
    precos = precos.dropna(subset=["market_price"]).copy()
    precos["item"] = precos["product_id"].astype(str) + "|" + precos["acabamento"]
    cambio = cambio.sort_values("data").set_index("data")
    d0 = precos["data"].min()
    v0 = cambio.loc[d0, "cotacao_venda"]
    cum = (1 + cambio["cdi_dia"] / 100).cumprod()
    fator = cum / cum.loc[d0]  # juros compostos só em dia útil (cdi_dia = 0 nos demais)
    p0 = precos[precos["data"] == d0].copy()
    p0["custo_unit"] = p0["market_price"] * v0
    cart = montar(p0)
    pivot = precos.pivot_table(index="data", columns="item", values="market_price", aggfunc="last").sort_index()
    pf, carregado = pivot.ffill(), pivot.isna() & pivot.ffill().notna()
    rows = []
    for d in pivot.index:
        compra = cambio.loc[d, "cotacao_compra"]
        if pd.isna(compra):
            continue
        for nome, (units, gasto) in cart.items():
            caixa = (ORC - gasto) * fator[d]
            val = sum(n * pf.at[d, i] for i, n in units.items() if pd.notna(pf.at[d, i])) * (1 - taxa) * compra
            rows.append((d, nome, val + caixa, any(bool(carregado.at[d, i]) for i in units)))
        rows.append((d, "dolar", ORC / v0 * compra, False))
        rows.append((d, "cdi", ORC * fator[d], False))
    df = pd.DataFrame(rows, columns=["data", "carteira", "valor_brl", "preco_carregado"])
    df["group_id"], df["taxa_venda"] = gid, taxa
    df["retorno_acumulado"] = df["valor_brl"] / ORC - 1
    return df[["data", "group_id", "carteira", "valor_brl", "retorno_acumulado", "taxa_venda", "preco_carregado"]]


def metricas(df):
    out = []
    for (c, t), g in df.groupby(["carteira", "taxa_venda"]):
        v = g.sort_values("data")["valor_brl"]
        out.append({"carteira": c, "taxa_venda": t, "retorno_acumulado": v.iloc[-1] / ORC - 1,
                    "perda_maxima": (v / v.cummax() - 1).min(), "dias_carregados": int(g["preco_carregado"].sum())})
    m = pd.DataFrame(out)
    cdi = m[m["carteira"] == "cdi"].set_index("taxa_venda")["retorno_acumulado"]
    m["excesso_sobre_cdi"] = m["retorno_acumulado"] - m["taxa_venda"].map(cdi)
    return m


def run():
    import duckdb
    from . import lake
    con = duckdb.connect(str(C.DB_PATH), read_only=True)
    precos, cambio = carregar(con, C.GROUP_ID)
    df = pd.concat([calcular(precos, cambio, t, C.GROUP_ID) for t in (C.TAXA_VENDA, 0.0)])
    df["data"] = pd.to_datetime(df["data"]).dt.date
    buf = io.BytesIO()
    pq.write_table(pa.Table.from_pandas(df, preserve_index=False), buf)
    lake.put_bytes(f"gold_turma/carteira/group_id={C.GROUP_ID}/carteira.parquet", buf.getvalue())
    print(metricas(df).round(4).to_string(index=False))


if __name__ == "__main__":
    run()
