"""Teste com VCR: a 1ª execução grava a resposta real do TCGCSV em cassettes/, as seguintes rodam sem rede.
Depois da 1ª execução, faça commit do arquivo de cassette."""
import re
import pytest
import vcr
from src import collect

pytestmark = pytest.mark.integracao


@vcr.use_cassette("tests/integracao/cassettes/last_updated.yaml", record_mode="once")
def test_last_updated_tem_data_iso():
    texto = collect.get(f"{collect.TCG}/last-updated.txt", text=True)
    assert re.match(r"\d{4}-\d{2}-\d{2}", texto.strip())
