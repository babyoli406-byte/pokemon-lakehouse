"""Apaga silver e gold DERIVADAS e reconstrói tudo a partir do raw: python -m src.reprocessar"""
from pathlib import Path
import duckdb
from . import config as C
from . import lake, silver, gold

TABELAS = ["colecao", "produto", "preco_diario", "cambio_diario", "cdi_diario"]


def contagens():
    con = duckdb.connect(str(C.DB_PATH), read_only=True)
    out = {t: con.execute(f"select count(*) from {t}").fetchone()[0]
           for t in ["fato_preco_diario", "fato_cambio_diario", "dim_produto", "dim_colecao"]}
    con.close()
    return out


def run():
    g = C.GROUP_ID
    for t in TABELAS:
        try:
            n = lake.delete_prefix(f"silver/{t}/group_id={g}/")
            print(f"silver/{t}: {n} objeto(s) apagado(s)")
        except Exception as e:  # a credencial da turma não permite apagar; a silver é sobrescrita
            print(f"silver/{t}: sem permissão para apagar ({type(e).__name__}); será sobrescrita")
    for suf in ("", ".wal"):
        p = Path(str(C.DB_PATH) + suf)
        if p.exists():
            p.unlink()
    r = silver.run()
    gold.run()
    c = contagens()
    print("RESULTADO silver:", r)
    print("RESULTADO gold:", c)
    return r, c


if __name__ == "__main__":
    run()
