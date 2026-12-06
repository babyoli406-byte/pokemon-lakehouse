from datetime import date
from src import silver

FECH = {"tipoBoletim": "Fechamento PTAX", "cotacaoCompra": 5.6928, "cotacaoVenda": 5.6934,
        "dataHoraCotacao": "2026-12-04 13:09:23.81406"}
ABERT = {"tipoBoletim": "Abertura", "cotacaoCompra": 5.6, "cotacaoVenda": 5.61,
         "dataHoraCotacao": "2026-12-04 10:11:11.068"}


def test_produtos_distingue_carta_e_selado():
    q = []
    payload = {"results": [
        {"productId": 1, "name": "Carta A", "imageUrl": "u", "url": "x",
         "extendedData": [{"name": "Rarity", "value": "Double Rare"}, {"name": "Number", "value": "001/142"}]},
        {"productId": 2, "name": "Booster Box", "extendedData": []}]}
    rows = silver.parse_produtos(payload, 23381, q)
    assert [r["tipo_produto"] for r in rows] == ["carta", "selado"]
    assert rows[0]["raridade"] == "Double Rare" and q == []


def test_preco_ausente_fica_nulo_e_negativo_vai_para_quarentena():
    q = []
    payload = {"results": [{"productId": 1, "subTypeName": "Normal", "marketPrice": None, "lowPrice": 1.0},
                           {"productId": 1, "subTypeName": "Holofoil", "marketPrice": -3.0}]}
    rows = silver.parse_precos(payload, 23381, "2026-12-04", "raw/k", q)
    assert len(rows) == 1 and rows[0]["market_price"] is None and rows[0]["low_price"] == 1.0
    assert rows[0]["chave_raw"] == "raw/k"
    assert len(q) == 1 and q[0]["tabela"] == "preco_diario"


def test_cambio_formato_original_do_banco_central():
    q = []
    rows = silver.parse_cambio({"value": [ABERT, FECH]}, "raw/k", "2026-12-04", q)
    assert len(rows) == 1 and rows[0]["data"] == date(2026, 12, 4)
    assert rows[0]["cotacao_venda"] == 5.6934 and rows[0]["boletim"] == "Fechamento"


def test_cambio_formato_com_envelope_de_04_12():
    q = []
    raw = {"data_coleta": "2026-12-04", "consultas": [
        {"dataCotacao": "2026-12-03", "resposta": {"value": []}},
        {"dataCotacao": "2026-12-04", "resposta": {"value": [ABERT, FECH]}}]}
    rows = silver.parse_cambio(raw, "raw/k", "2026-12-04", q)
    assert len(rows) == 1 and rows[0]["data"] == date(2026, 12, 4)


def test_cdi_converte_data_brasileira():
    rows = silver.parse_cdi([{"data": "04/12/2026", "valor": "0.055131"}], "raw/k", [])
    assert rows[0]["data"] == date(2026, 12, 4) and rows[0]["taxa_dia"] == 0.055131
