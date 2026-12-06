"""Silver (contrato comum da turma) reconstruída a partir do bruto: python -m src.silver"""
import io
import json
from datetime import datetime
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from pydantic import ValidationError
from . import config as C
from . import lake
from .models import Colecao, Produto, PrecoDiario, CambioDiario, CdiDiario

S = pa.string()
SCHEMAS = {
    "colecao": pa.schema([("group_id", pa.int32()), ("nome", S), ("sigla", S),
                          ("data_lancamento", pa.date32()), ("responsavel", S)]),
    "produto": pa.schema([("product_id", pa.int32()), ("group_id", pa.int32()), ("nome", S),
                          ("tipo_produto", S), ("raridade", S), ("numero", S), ("image_url", S), ("url", S)]),
    "preco_diario": pa.schema([("data", pa.date32()), ("product_id", pa.int32()), ("group_id", pa.int32()),
                               ("acabamento", S), ("market_price", pa.float64()), ("low_price", pa.float64()),
                               ("mid_price", pa.float64()), ("high_price", pa.float64()), ("moeda", S),
                               ("fonte", S), ("chave_raw", S)]),
    "cambio_diario": pa.schema([("data", pa.date32()), ("cotacao_compra", pa.float64()),
                                ("cotacao_venda", pa.float64()), ("data_hora_cotacao", pa.timestamp("us")),
                                ("boletim", S), ("chave_raw", S)]),
    "cdi_diario": pa.schema([("data", pa.date32()), ("taxa_dia", pa.float64()), ("chave_raw", S)]),
}


def valida(modelo, tabela, quarentena, **kw):
    try:
        return modelo(**kw).model_dump()
    except ValidationError as e:
        quarentena.append({"tabela": tabela, "motivo": str(e), "registro": json.loads(json.dumps(kw, default=str))})
        return None


def _ext(p):
    return {e["name"]: e["value"] for e in p.get("extendedData", [])}


def parse_produtos(payload, g, quarentena):
    rows = []
    for p in payload["results"]:
        e = _ext(p)
        row = valida(Produto, "produto", quarentena, product_id=p["productId"], group_id=g, nome=p["name"],
                     tipo_produto="carta" if ("Rarity" in e or "Number" in e) else "selado",
                     raridade=e.get("Rarity"), numero=e.get("Number"),
                     image_url=p.get("imageUrl"), url=p.get("url"))
        if row:
            rows.append(row)
    return rows


def parse_precos(payload, g, dia, chave, quarentena):
    rows = []
    for x in payload["results"]:
        row = valida(PrecoDiario, "preco_diario", quarentena, data=dia, product_id=x["productId"], group_id=g,
                     acabamento=x.get("subTypeName") or "Normal", market_price=x.get("marketPrice"),
                     low_price=x.get("lowPrice"), mid_price=x.get("midPrice"),
                     high_price=x.get("highPrice"), chave_raw=chave)
        if row:
            rows.append(row)
    return rows


def parse_cambio(raw, chave, dia_particao, quarentena):
    """Aceita a resposta original do Banco Central e o envelope usado em 04/12/2026."""
    consultas = raw["consultas"] if "consultas" in raw else [{"dataCotacao": dia_particao, "resposta": raw}]
    rows = []
    for c in consultas:
        for v in c["resposta"].get("value", []):
            if str(v.get("tipoBoletim", "")).startswith("Fechamento"):
                row = valida(CambioDiario, "cambio_diario", quarentena, data=c["dataCotacao"],
                             cotacao_compra=v["cotacaoCompra"], cotacao_venda=v["cotacaoVenda"],
                             data_hora_cotacao=v["dataHoraCotacao"], boletim="Fechamento", chave_raw=chave)
                if row:
                    rows.append(row)
    return rows


def parse_cdi(raw, chave, quarentena):
    rows = []
    for x in raw:
        dd, mm, yy = x["data"].split("/")
        row = valida(CdiDiario, "cdi_diario", quarentena, data=f"{yy}-{mm}-{dd}",
                     taxa_dia=float(x["valor"]), chave_raw=chave)
        if row:
            rows.append(row)
    return rows


def grava(tabela, rows, key):
    df = pd.DataFrame(rows, columns=SCHEMAS[tabela].names)
    buf = io.BytesIO()
    pq.write_table(pa.Table.from_pandas(df, schema=SCHEMAS[tabela], preserve_index=False), buf)
    lake.put_bytes(key, buf.getvalue())


def run():
    g = C.GROUP_ID
    nome, sigla, lanc = C.COLECOES[g]
    base = f"group_id={g}"
    q = []
    r = valida(Colecao, "colecao", q, group_id=g, nome=nome, sigla=sigla, data_lancamento=lanc,
               responsavel=C.RESPONSAVEL)
    grava("colecao", [r], f"silver/colecao/{base}/colecao.parquet")

    chaves = sorted(lake.list_keys(f"raw/tcgplayer/{base}/"))
    pk = [k for k in chaves if k.endswith("products.json")]
    prods = parse_produtos(lake.get_json(pk[-1]), g, q)
    grava("produto", prods, f"silver/produto/{base}/produto.parquet")

    for k in (k for k in chaves if k.endswith("prices.json")):
        dia = k.split("data=")[1].split("/")[0]
        rows = parse_precos(lake.get_json(k), g, dia, k, q)
        grava("preco_diario", rows, f"silver/preco_diario/{base}/data={dia}/preco.parquet")

    cambio = {}
    for k in lake.list_keys(f"raw/bcb_ptax/{base}/"):
        dia = k.split("data=")[1].split("/")[0]
        for row in parse_cambio(lake.get_json(k), k, dia, q):
            cambio[row["data"]] = row
    grava("cambio_diario", list(cambio.values()), f"silver/cambio_diario/{base}/cambio.parquet")

    cdi = {}
    for k in sorted(lake.list_keys(f"raw/bcb_cdi/{base}/")):
        for row in parse_cdi(lake.get_json(k), k, q):
            cdi[row["data"]] = row
    grava("cdi_diario", list(cdi.values()), f"silver/cdi_diario/{base}/cdi.parquet")

    if q:
        ts = datetime.utcnow().strftime("%Y%m%dT%H%M%S")
        lake.put_bytes(f"quarentena/{base}/{ts}.json", json.dumps(q, ensure_ascii=False).encode())
    print(f"silver ok: {len(prods)} produtos, {len(cambio)} dias de PTAX, {len(cdi)} de CDI, "
          f"{len(q)} registro(s) em quarentena.")
    return {"produtos": len(prods), "ptax": len(cambio), "cdi": len(cdi), "quarentena": len(q)}


if __name__ == "__main__":
    run()
