import json
import boto3
from botocore.client import Config
from botocore.exceptions import ClientError
from . import config as C

_client = None
_override = {"client": None, "bucket": None}


class ChaveJaExiste(Exception):
    """O raw é imutável: gravar em uma chave existente é recusado."""


def configure(client=None, bucket=None):
    """Permite trocar cliente e bucket (usado nos testes de integração com MinIO)."""
    _override["client"], _override["bucket"] = client, bucket


def _bucket():
    return _override["bucket"] or C.S3_BUCKET


def s3():
    global _client
    if _override["client"] is not None:
        return _override["client"]
    if _client is None:
        _client = boto3.client(
            "s3", endpoint_url=C.S3_ENDPOINT, aws_access_key_id=C.S3_ACCESS_KEY,
            aws_secret_access_key=C.S3_SECRET_KEY, region_name=C.S3_REGION,
            config=Config(signature_version="s3v4", s3={"addressing_style": "path"}))
    return _client


def exists(key):
    try:
        s3().head_object(Bucket=_bucket(), Key=key)
        return True
    except ClientError:
        return False


def put_bytes(key, data, content_type="application/octet-stream"):
    s3().put_object(Bucket=_bucket(), Key=key, Body=data, ContentType=content_type)


def gravar_raw(key, obj):
    """Grava a resposta original da fonte. Recusa (ChaveJaExiste) se a chave já existe."""
    if exists(key):
        raise ChaveJaExiste(key)
    put_bytes(key, json.dumps(obj, ensure_ascii=False).encode(), "application/json")


def write_once(key, obj):
    """Como gravar_raw, mas devolve False em vez de levantar erro quando a chave já existe."""
    try:
        gravar_raw(key, obj)
        return True
    except ChaveJaExiste:
        return False


def get_json(key):
    return json.loads(s3().get_object(Bucket=_bucket(), Key=key)["Body"].read())


def list_keys(prefix):
    for page in s3().get_paginator("list_objects_v2").paginate(Bucket=_bucket(), Prefix=prefix):
        for o in page.get("Contents", []):
            yield o["Key"]


def list_prefixes(prefix):
    for page in s3().get_paginator("list_objects_v2").paginate(Bucket=_bucket(), Prefix=prefix, Delimiter="/"):
        for p in page.get("CommonPrefixes", []):
            yield p["Prefix"]


def delete_prefix(prefix):
    """Apaga objetos DERIVADOS (silver/gold). Nunca usar em raw/."""
    assert not prefix.startswith("raw/"), "raw é imutável"
    n = 0
    for k in list(list_keys(prefix)):
        s3().delete_object(Bucket=_bucket(), Key=k)
        n += 1
    return n
