"""Confere nomes e tipos da silver publicada contra o contrato: python -m src.contrato"""
import duckdb
from . import config as C
from . import gold, silver

TIPO = {"int32": "INTEGER", "string": "VARCHAR", "date32[day]": "DATE", "double": "DOUBLE",
        "timestamp[us]": "TIMESTAMP"}
PADRAO = {"colecao": "colecao/group_id={g}/colecao", "produto": "produto/group_id={g}/produto",
          "preco_diario": "preco_diario/group_id={g}/*/preco", "cambio_diario": "cambio_diario/group_id={g}/cambio",
          "cdi_diario": "cdi_diario/group_id={g}/cdi"}


def run():
    con = duckdb.connect()
    gold.conectar_s3(con)
    divergencias = 0
    for tabela, schema in silver.SCHEMAS.items():
        caminho = f"s3://{C.S3_BUCKET}/silver/" + PADRAO[tabela].format(g=C.GROUP_ID) + ".parquet"
        real = {r[0]: r[1] for r in con.execute(
           f"describe select * from read_parquet('{caminho}', union_by_name=true, hive_partitioning=false)").fetchall()}
        esperado = {f.name: TIPO[str(f.type)] for f in schema}
        for col, tipo in esperado.items():
            if real.get(col) != tipo:
                divergencias += 1
                print(f"DIVERGE {tabela}.{col}: esperado {tipo}, encontrado {real.get(col)}")
        for col in set(real) - set(esperado):
            divergencias += 1
            print(f"DIVERGE {tabela}.{col}: coluna fora do contrato")
        print(f"{tabela}: {len(esperado)} colunas conferidas")
    print("CONTRATO OK" if divergencias == 0 else f"{divergencias} divergência(s)")
    return divergencias


if __name__ == "__main__":
    raise SystemExit(1 if run() else 0)
