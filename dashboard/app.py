"""streamlit run dashboard/app.py   (precisa de data/gold.duckdb: python -m src.gold)"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import duckdb
import pandas as pd
import plotly.express as px
import streamlit as st
from src import carteira as cart
from src import config as C

st.set_page_config(page_title="Pokémon TCG como ativo", layout="wide")
con = duckdb.connect(str(C.DB_PATH), read_only=True)
q = lambda sql, *p: con.execute(sql, list(p)).df()

cols = q("select * from dim_colecao order by data_lancamento")
datas = q("select distinct data from fato_preco_diario order by 1")["data"].tolist()
st.title("Cartas Pokémon como ativo de coleção")
with st.sidebar:
    _ids = cols["group_id"].tolist()
    nome = st.selectbox("Minha coleção", cols["nome"].tolist(),
                        index=_ids.index(C.GROUP_ID) if C.GROUP_ID in _ids else 0)
    moeda = st.radio("Moeda", ["R$", "US$"])
gid = int(cols.loc[cols["nome"] == nome, "group_id"].iloc[0])
PX = "market_price_brl" if moeda == "R$" else "market_price"
datas_c = q("select distinct data from fato_preco_diario where group_id = ? order by 1", gid)["data"].tolist()
if len(datas_c) < 2:
    st.warning("A coleção escolhida tem só um dia de preço; as perguntas dependem de histórico.")
    st.stop()
_fmt = lambda d: f"{pd.Timestamp(d):%d/%m/%Y}"
with st.sidebar:
    ini = st.selectbox("Data inicial", datas_c, index=0, format_func=_fmt)
    fim = st.selectbox("Data final", datas_c, index=len(datas_c) - 1, format_func=_fmt)
if ini >= fim:
    st.error("A data inicial precisa ser anterior à final.")
    st.stop()
st.caption(f"Período da coleção: {_fmt(ini)} a {_fmt(fim)} ({len(datas_c)} dias com preço; a turma tem {len(datas)})")


def indice(df, chave):
    """Índice base 100: soma dos itens no dia / soma dos mesmos itens no 1º dia (robusto a itens sem preço)."""
    v0 = df[df["data"] == df["data"].min()].set_index(chave)["v"].rename("v0")
    m = df.join(v0, on=chave, how="inner").groupby("data")[["v", "v0"]].sum()
    return (m["v"] / m["v0"] * 100).rename("indice").reset_index()


t1, t2, t3, t4, t5, t6, t7 = st.tabs(["1 Altas e baixas", "2 Selado vs cartas", "3 Turma", "4 Concentração",
                                       "5 Risco × retorno", "Desafio R$ 1.000", "Origem"])

with t1:
    d = q("""
    with i as (select product_id, acabamento, market_price p0, cotacao_venda x0 from fato_preco_diario
               where group_id=? and data=? and market_price > 1),
         f as (select product_id, acabamento, market_price p1, cotacao_venda x1 from fato_preco_diario
               where group_id=? and data=? and market_price > 0)
    select p.nome, p.raridade, p.image_url, p.url, acabamento, p0, p1, x0, x1,
           p1/p0-1 as efeito_carta, x1/x0-1 as efeito_cambio, (p1/p0-1)*(x1/x0-1) as efeito_cruzado,
           (p1*x1)/(p0*x0)-1 as variacao_brl
    from i join f using (product_id, acabamento) join dim_produto p using (product_id)
    where p.tipo_produto = 'carta' and (p.raridade is null or p.raridade <> 'Code Card')""", gid, ini, gid, fim)
    cfg = {"image_url": st.column_config.ImageColumn("carta"), "url": st.column_config.LinkColumn("TCGplayer"),
           **{c: st.column_config.NumberColumn(format="percent") for c in
              ["efeito_carta", "efeito_cambio", "efeito_cruzado", "variacao_brl"]}}
    show = ["image_url", "nome", "raridade", "acabamento", "p0", "p1", "efeito_carta", "efeito_cambio",
            "efeito_cruzado", "variacao_brl", "url"]
    st.subheader("Mais valorizadas")
    st.dataframe(d.nlargest(10, "variacao_brl")[show], column_config=cfg, hide_index=True)
    st.subheader("Mais desvalorizadas")
    st.dataframe(d.nsmallest(10, "variacao_brl")[show], column_config=cfg, hide_index=True)
    st.caption("(1+r_brl) = (1+r_carta)(1+r_câmbio). Só cartas acima de US$ 1 no primeiro dia; Code Card fora. "
               "p0/p1 em US$.")

with t2:
    d = q(f"""select f.data, f.product_id || '|' || f.acabamento item, f.{PX} v, p.tipo_produto, p.raridade
              from fato_preco_diario f join dim_produto p on p.product_id=f.product_id
              where f.group_id=? and f.{PX} is not null""", gid)
    sel = indice(d[d["tipo_produto"] == "selado"], "item").assign(serie="Selados (média)")
    car = indice(d[(d["tipo_produto"] == "carta") & d["raridade"].isin(C.RARAS)], "item").assign(
        serie="Cartas Double Rare+ (soma)")
    st.plotly_chart(px.line(pd.concat([sel, car]), x="data", y="indice", color="serie"), width="stretch")

with t3:
    d = q(f"""select f.data, f.group_id, c.nome, f.product_id, max(f.{PX}) v
              from fato_preco_diario f join dim_produto p on p.product_id=f.product_id
              join dim_colecao c on c.group_id=f.group_id
              where p.tipo_produto='carta' and (p.raridade is null or p.raridade <> 'Code Card')
                and f.{PX} is not null group by all""")
    linhas = [indice(g.drop(columns="nome"), "product_id").assign(serie=n) for n, g in d.groupby("nome")]
    cb = q("select data, cotacao_venda from fato_cambio_diario where cotacao_venda is not null order by data")
    cb = cb[cb["data"] >= pd.Timestamp(ini)]
    linhas.append(pd.DataFrame({"data": cb["data"], "indice": cb["cotacao_venda"] / cb["cotacao_venda"].iloc[0] * 100,
                                "serie": "PTAX"}))
    fig = px.line(pd.concat(linhas), x="data", y="indice", color="serie")
    fig.for_each_trace(lambda t: t.update(line_width=5) if t.name == nome else None)
    st.plotly_chart(fig, width="stretch")
    st.caption("Valor = um exemplar de cada carta (acabamento mais caro do dia).")

with t4:
    d = q(f"""select c.nome, p.raridade, max(f.{PX}) v from fato_preco_diario f
              join dim_produto p on p.product_id=f.product_id join dim_colecao c on c.group_id=f.group_id
              where f.data=? and p.tipo_produto='carta' and (p.raridade is null or p.raridade <> 'Code Card')
                and f.{PX} is not null group by c.nome, p.product_id, p.raridade""", fim)
    d["raridade"] = d["raridade"].fillna("Sem raridade")
    part = d.groupby(["nome", "raridade"])["v"].sum().reset_index()
    fig4 = px.bar(part, x="nome", y="v", color="raridade")
    fig4.update_layout(barnorm="percent")
    st.plotly_chart(fig4, width="stretch")
    n80 = {n: int((g["v"].sort_values(ascending=False).cumsum() / g["v"].sum() < 0.8).sum() + 1)
           for n, g in d.groupby("nome")}
    st.dataframe(pd.Series(n80, name="cartas que somam 80% do valor"), width="stretch")

with t5:
    d = q(f"""select f.data, c.sigla, p.nome, p.image_url, p.url, f.product_id || '|' || f.acabamento item,
                     f.{PX} v, f.market_price usd from fato_preco_diario f
              join dim_produto p on p.product_id=f.product_id join dim_colecao c on c.group_id=f.group_id
              where p.tipo_produto='carta' and (p.raridade is null or p.raridade <> 'Code Card')
                and f.{PX} is not null order by f.data""")
    primeiro = d.sort_values("data").groupby("item")["usd"].first()  # 1º preço de cada item
    d = d[d["item"].map(primeiro) > 5]
    d["ret_dia"] = d.groupby("item")["v"].pct_change()
    r = (d.groupby(["item", "sigla", "nome", "image_url", "url"])
         .agg(ret=("v", lambda s: s.iloc[-1] / s.iloc[0] - 1), vol=("ret_dia", "std"))
         .reset_index().dropna().reset_index(drop=True))
    fig = px.scatter(r, x="vol", y="ret", hover_name="nome", hover_data=["sigla"])
    ev = st.plotly_chart(fig, width="stretch", on_select="rerun", selection_mode="points", key="p5")
    pts = ev.selection["points"] if ev and ev.selection else []
    if pts:
        row = r.iloc[pts[0]["point_index"]]
        c1, c2 = st.columns([1, 3])
        c1.image(row["image_url"], width=160)
        c2.markdown(f"**{row['nome']}** ({row['sigla']}) · [página no TCGplayer]({row['url']})")
        c2.write(f"Retorno no período: {row['ret']:.1%} · desvio-padrão diário: {row['vol']:.2%}")
    else:
        st.caption("Clique em um ponto do gráfico para ver a imagem e o link da carta.")
    r["retorno_por_risco"] = r["ret"] / r["vol"].replace(0, float("nan"))
    st.dataframe(r.nlargest(10, "retorno_por_risco")[["image_url", "sigla", "nome", "ret", "vol", "url"]],
                 column_config={"image_url": st.column_config.ImageColumn("carta"),
                                "url": st.column_config.LinkColumn("TCGplayer")}, hide_index=True)

with t6:
    siglas = cols.set_index("group_id")["sigla"].to_dict()
    todas, mets = [], []
    for g in cols["group_id"]:
        p, c = cart.carregar(con, int(g))
        if p.empty:
            continue
        for t in (C.TAXA_VENDA, 0.0):
            df = cart.calcular(p, c, t, int(g))
            todas.append(df)
            mets.append(cart.metricas(df).assign(group_id=int(g), sigla=siglas[int(g)]))
    allc, m = pd.concat(todas), pd.concat(mets)
    tx = st.radio("Taxa de venda", [f"{C.TAXA_VENDA:.0%}", "0%"], horizontal=True)
    t_sel = C.TAXA_VENDA if tx != "0%" else 0.0
    own = allc[(allc["group_id"] == gid) & (allc["taxa_venda"] == t_sel)]
    st.plotly_chart(px.line(own, x="data", y="valor_brl", color="carteira"), width="stretch")
    mm = m[m["taxa_venda"] == t_sel]
    st.dataframe(mm[mm["group_id"] == gid].drop(columns=["group_id", "taxa_venda"]), hide_index=True)
    st.subheader("Placar da turma")
    r = mm.pivot(index="sigla", columns="carteira", values="retorno_acumulado")
    st.write(f"Selado ganhou do CDI em {int((r['selado'] > r['cdi']).sum())} de {len(r)} coleções; "
             f"a cesta de raras ganhou do dólar em {int((r['cesta_raras'] > r['dolar']).sum())}.")
    st.write(f"Menor perda máxima entre as carteiras de cartas/selados: "
             f"{mm[mm.carteira.isin(['selado','cesta_raras','propria'])].sort_values('perda_maxima', ascending=False).iloc[0]['sigla']}")
    st.dataframe(mm.drop(columns=["group_id"]), hide_index=True)


with t7:
    st.subheader("Descer até a origem")
    st.caption("Escolha um dia e parte do nome: cada linha do fato mostra o arquivo bruto de onde veio (chave_raw).")
    termo = st.text_input("Nome do produto (parte do nome)")
    dia = st.selectbox("Dia", datas_c, index=len(datas_c) - 1, key="dia_origem", format_func=_fmt)
    o = q("""select f.data, c.sigla, p.nome, f.acabamento, f.market_price, f.cotacao_venda, f.data_ptax,
                    f.market_price_brl, f.chave_raw
             from fato_preco_diario f join dim_produto p on p.product_id = f.product_id
             join dim_colecao c on c.group_id = f.group_id
             where f.data = ? and p.nome ilike ? order by f.market_price desc nulls last limit 50""",
          dia, f"%{termo}%")
    st.dataframe(o, hide_index=True, width="stretch")
    if not o.empty:
        st.code(f"s3://{C.S3_BUCKET}/{o.iloc[0]['chave_raw']}")


