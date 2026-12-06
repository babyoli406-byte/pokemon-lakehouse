import pytest
import requests
from src import collect


class Resp:
    def __init__(self, status, data=None):
        self.status_code, self._data, self.text = status, data, str(data)

    def json(self):
        return self._data

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(str(self.status_code))


def _prepara(monkeypatch, respostas):
    esperas, chamadas = [], []

    def fake_get(*a, **k):
        chamadas.append(1)
        return respostas.pop(0)

    monkeypatch.setattr(collect.requests, "get", fake_get)
    monkeypatch.setattr(collect.time, "sleep", lambda s: esperas.append(s))
    return esperas, chamadas


def test_repete_com_espera_crescente(monkeypatch):
    esperas, _ = _prepara(monkeypatch, [Resp(503), Resp(503), Resp(200, {"ok": 1})])
    assert collect.get("http://x") == {"ok": 1}
    assert [e for e in esperas if e >= 2] == [2, 4]


def test_desiste_depois_das_tentativas(monkeypatch):
    _, chamadas = _prepara(monkeypatch, [Resp(503)] * 3)
    with pytest.raises(requests.ConnectionError):
        collect.get("http://x", tentativas=3)
    assert len(chamadas) == 3


def test_erro_404_nao_repete(monkeypatch):
    _, chamadas = _prepara(monkeypatch, [Resp(404)])
    with pytest.raises(requests.HTTPError):
        collect.get("http://x")
    assert len(chamadas) == 1
