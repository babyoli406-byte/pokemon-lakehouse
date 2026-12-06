"""Integração com MinIO real em contêiner (precisa de Docker; rode no Codespace)."""
import boto3
import pytest
from botocore.client import Config

pytest.importorskip("testcontainers")
from testcontainers.minio import MinioContainer  # noqa: E402

from src import collect, lake  # noqa: E402
from src import config as C  # noqa: E402

pytestmark = pytest.mark.integracao


@pytest.fixture(scope="module")
def minio_lake():
    try:
        import docker
        docker.from_env().ping()
    except Exception as e:
        pytest.skip(f"Docker indisponível: {e}")
    with MinioContainer() as minio:
        cfg = minio.get_config()
        client = boto3.client("s3", endpoint_url=f"http://{cfg['endpoint']}",
                              aws_access_key_id=cfg["access_key"], aws_secret_access_key=cfg["secret_key"],
                              region_name="us-east-1",
                              config=Config(signature_version="s3v4", s3={"addressing_style": "path"}))
        client.create_bucket(Bucket="tcg")
        lake.configure(client, "tcg")
        yield client
        lake.configure(None, None)


def test_gravador_recusa_sobrescrita_e_preserva_o_original(minio_lake):
    chave = "raw/teste/group_id=1/data=2026-12-04/prices.json"
    lake.gravar_raw(chave, {"v": 1})
    with pytest.raises(lake.ChaveJaExiste):
        lake.gravar_raw(chave, {"v": 2})
    assert lake.get_json(chave) == {"v": 1}


def test_coleta_duas_vezes_no_mesmo_dia_nao_altera_nada(minio_lake, monkeypatch, capsys):
    def fake_get(url, text=False, **kw):
        if "last-updated" in url:
            return "2026-12-04T20:03:55+0000"
        if url.endswith("/products") or url.endswith("/prices"):
            return {"results": []}
        if "olinda" in url:
            return {"value": []}
        if "bcdata" in url:
            return []
        raise AssertionError(url)

    monkeypatch.setattr(collect, "get", fake_get)
    monkeypatch.setattr(C, "GROUP_ID", 23381)
    collect.run()
    antes = sorted(lake.list_keys("raw/"))
    collect.run()
    depois = sorted(lake.list_keys("raw/"))
    assert antes == depois
    assert len([k for k in antes if "group_id=23381" in k]) == 4
    assert "0 objeto(s) novo(s)" in capsys.readouterr().out
