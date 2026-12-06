"""Gold dimensional (DuckDB) sobre a silver de TODAS as coleções: python -m src.gold"""
import duckdb
from . import config as C

SQL_DIMS = """
create or replace table dim_colecao as
select group_id, nome, sigla, data_lancamento, responsavel,
       case when group_id >= 24380 then 'Mega Evolution' else 'Scarlet & Violet' end as serie
from silver_colecao;

create or replace table dim_produto as
select product_id, group_id, nome, tipo_produto,
       case when tipo_produto <> 'selado' then null
            when nome ilike '%booster box%' and nome not ilike '%case%' then 'Booster Box'
            when nome ilike '%elite trainer box%' then 'Elite Trainer Box'
            when nome ilike '%bundle%' then 'Booster Bundle'
            when nome ilike '%blister%' then 'Blister'
            else 'Outro selado' end as categoria_selado,
       raridade, numero, image_url, url
from silver_produto;

create or replace table dim_acabamento as select distinct acabamento from silver_preco;

create or replace table dim_data as
select d::date as data, dayname(d) as dia_semana, weekofyear(d) as semana, month(d) as mes
from generate_series((select min(data) from silver_preco), (select max(data) from silver_preco),
                     interval 1 day) t(d);
"""

# Regra da última cotação conhecida: nunca usa PTAX posterior ao dia do preço (ASOF: data_ptax <= data).
SQL_CAMBIO = """
create or replace table fato_cambio_diario as
select d.data, c.data as data_ptax, c.cotacao_compra, c.cotacao_venda, coalesce(i.taxa_dia, 0) as cdi_dia
from dim_data d
asof left join (select data, any_value(cotacao_compra) cotacao_compra, any_value(cotacao_venda) cotacao_venda
                from silver_cambio group by data) c on d.data >= c.data
left join (select data, any_value(taxa_dia) taxa_dia from silver_cdi group by data) i on i.data = d.data;
"""

SQL_FATO = """
create or replace table fato_preco_diario as
select p.data, p.group_id, p.product_id, p.acabamento, p.market_price, p.low_price, p.mid_price, p.high_price,
       c.cotacao_venda, c.data_ptax, p.market_price * c.cotacao_venda as market_price_brl, p.chave_raw
from (select * from silver_preco
      qualify row_number() over (partition by data, group_id, product_id, acabamento order by chave_raw) = 1) p
left join fato_cambio_diario c on c.data = p.data;
"""


def conectar_s3(con):
    con.execute("install httpfs; load httpfs;")
    host = C.S3_ENDPOINT.replace("https://", "").replace("http://", "")
    ssl = "true" if C.S3_ENDPOINT.startswith("https") else "false"
    con.execute(f"set s3_endpoint='{host}'; set s3_url_style='path'; set s3_use_ssl={ssl}; "
                f"set s3_region='{C.S3_REGION}'; set s3_access_key_id='{C.S3_ACCESS_KEY}'; "
                f"set s3_secret_access_key='{C.S3_SECRET_KEY}';")


def run():
    C.DB_PATH.parent.mkdir(exist_ok=True)
    con = duckdb.connect(str(C.DB_PATH))
    conectar_s3(con)
    b = C.S3_BUCKET
    for tab, pat in [("silver_colecao", "colecao/*/colecao"), ("silver_produto", "produto/*/produto"),
                     ("silver_preco", "preco_diario/*/*/preco"), ("silver_cambio", "cambio_diario/*/cambio"),
                     ("silver_cdi", "cdi_diario/*/cdi")]:
        con.execute(f"create or replace table {tab} as select * from read_parquet('s3://{b}/silver/{pat}.parquet')")
    con.execute(SQL_DIMS)
    con.execute(SQL_CAMBIO)
    con.execute(SQL_FATO)
    if C.GROUP_ID:
        for t in ["dim_colecao", "dim_produto", "dim_acabamento", "dim_data", "fato_preco_diario",
                  "fato_cambio_diario"]:
            try:
                con.execute(f"copy {t} to 's3://{b}/gold/group_id={C.GROUP_ID}/{t}.parquet' (format parquet)")
            except Exception as e:  # gold local continua válida
                print("não consegui exportar", t, e)
    print(con.execute("select count(*) from fato_preco_diario").fetchone()[0], "linhas em fato_preco_diario")
    con.close()


if __name__ == "__main__":
    run()
