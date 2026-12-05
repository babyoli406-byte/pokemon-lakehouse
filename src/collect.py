"""Coletor diário (bruto imutável) -> tcg/raw/...

  python -m src.collect --livres   # mostra quais coleções já foram escolhidas por colegas
  python -m src.collect            # coleta o dia (GROUP_ID do .env), idempotente
"""
import argparse
import time
from datetime import date, timedelta
import requests
from . import config as C
from . import lake

TCG = "https://tcgcsv.com"
H = {"User-Agent": "colecao-mackenzie-mba/1.0"}
OLINDA = ("https://olinda.bcb.gov.br/olinda/servico/PTAX/versao/v1/odata/CotacaoMoedaDia("
          "moeda=@moeda,dataCotacao=@dataCotacao)?@moeda='USD'&@dataCotacao='{d}'&$format=json")
SGS12 = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.12/dados?formato=json&dataInicial={a}&dataFinal={b}"


RETRY_STATUS = {429, 500, 502, 503, 504}


def get(url, text=False, tentativas=5, espera_base=2):
    """GET com pausa de 150 ms e repetição com espera crescente (2, 4, 8, 16 s) em 429/5xx/timeout."""
    for i in range(tentativas):
        time.sleep(0.15)
        try:
            r = requests.get(url, headers=H, timeout=60)
            if r.status_code in RETRY_STATUS:
                raise requests.ConnectionError(f"HTTP {r.status_code}")
            r.raise_for_status()
            return r.text if text else r.json()
        except (requests.ConnectionError, requests.Timeout) as e:
            if i == tentativas - 1:
                raise
            espera = min(espera_base * 2 ** i, 120)
            print(f"tentativa {i + 1} falhou ({e}); nova tentativa em {espera}s")
            time.sleep(espera)


def livres():
    tomadas = {int(p.split("group_id=")[1].strip("/")) for p in lake.list_prefixes("raw/tcgplayer/")
               if "group_id=" in p}
    for gid, (nome, sigla, lanc) in C.COLECOES.items():
        print(f"{'TOMADA' if gid in tomadas else 'livre ':7} {gid} {sigla} {nome} ({lanc})")


def ptax_do_dia(d: date):
    """PTAX do dia; em dia sem boletim consulta até 5 dias para trás (bruto guarda todas as consultas)."""
    consultas = []
    for i in range(6):
        dd = d - timedelta(days=i)
        resp = get(OLINDA.format(d=dd.strftime("%m-%d-%Y")))
        consultas.append({"dataCotacao": dd.isoformat(), "resposta": resp})
        if any(v.get("tipoBoletim", "").startswith("Fechamento") for v in resp.get("value", [])):
            break
    return {"data_coleta": d.isoformat(), "consultas": consultas}


def listar():
    for k in lake.list_keys("raw/"):
        if f"group_id={C.GROUP_ID}/" in k:
            print(k)


def run():
    g = C.GROUP_ID
    assert g in C.COLECOES, "Defina GROUP_ID no .env com um groupId da tabela do projeto."
    day = get(f"{TCG}/last-updated.txt", text=True).strip()[:10]
    d = date.fromisoformat(day)
    sufixo = f"group_id={g}/data={day}"
    novos = []
    k = f"raw/tcgplayer/{sufixo}/products.json"
    if not lake.exists(k):
        novos.append(lake.write_once(k, get(f"{TCG}/tcgplayer/3/{g}/products")))
    k = f"raw/tcgplayer/{sufixo}/prices.json"
    if not lake.exists(k):
        novos.append(lake.write_once(k, get(f"{TCG}/tcgplayer/3/{g}/prices")))
    k = f"raw/bcb_ptax/{sufixo}/cotacao.json"
    if not lake.exists(k):
        novos.append(lake.write_once(k, get(OLINDA.format(d=d.strftime("%m-%d-%Y")))))
    k = f"raw/bcb_cdi/{sufixo}/cdi.json"
    if not lake.exists(k):
        a, b = (d - timedelta(days=14)).strftime("%d/%m/%Y"), d.strftime("%d/%m/%Y")
        novos.append(lake.write_once(k, get(SGS12.format(a=a, b=b))))
    print(f"{day}: {sum(novos)} objeto(s) novo(s) gravado(s); o restante já existia.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--livres", action="store_true")
    ap.add_argument("--listar", action="store_true")
    a = ap.parse_args()
    livres() if a.livres else listar() if a.listar else run()
