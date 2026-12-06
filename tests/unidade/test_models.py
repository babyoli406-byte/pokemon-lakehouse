import pytest
from pydantic import ValidationError
from src.models import PrecoDiario, CambioDiario, Produto


def _preco(**kw):
    base = dict(data="2026-12-04", product_id=1, group_id=23381, acabamento="Normal", chave_raw="raw/x")
    base.update(kw)
    return PrecoDiario(**base)


def test_preco_nulo_continua_nulo_e_nao_vira_zero():
    assert _preco(market_price=None).market_price is None


def test_preco_negativo_e_rejeitado():
    with pytest.raises(ValidationError):
        _preco(market_price=-1.0)


def test_cambio_so_aceita_boletim_de_fechamento():
    with pytest.raises(ValidationError):
        CambioDiario(data="2026-12-04", cotacao_compra=5.6, cotacao_venda=5.7,
                     data_hora_cotacao="2026-12-04 13:09:23", boletim="Abertura", chave_raw="raw/x")


def test_cambio_nao_aceita_cotacao_nao_positiva():
    with pytest.raises(ValidationError):
        CambioDiario(data="2026-12-04", cotacao_compra=0, cotacao_venda=5.7,
                     data_hora_cotacao="2026-12-04 13:09:23", boletim="Fechamento", chave_raw="raw/x")


def test_produto_tipo_invalido_e_rejeitado():
    with pytest.raises(ValidationError):
        Produto(product_id=1, group_id=1, nome="x", tipo_produto="outro")
