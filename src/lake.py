import json
import boto3
from botocore.client import Config
from botocore.exceptions import ClientError
from . import config as C

_client = None


def s3():
    global _client
    if _client is None:
        _client = boto3.client(
            "s3", endpoint_url=C.S3_ENDPOINT, aws_access_key_id=C.S3_ACCESS_KEY,
            aws_secret_access_key=C.S3_SECRET_KEY, region_name=C.S3_REGION,
            config=Config(signature_version="s3v4", s3={"addressing_style": "path"}))
    return _client


def exists(key):
    try:
        s3().head_object(Bucket=C.S3_BUCKET, Key=key)
        return True
    except ClientError:
        return False


def put_bytes(key, data, content_type="application/octet-stream"):
    s3().put_object(Bucket=C.S3_BUCKET, Key=key, Body=data, ContentType=content_type)


def write_once(key, obj):
    """Bruto é imutável: só grava se a chave ainda não existe. Retorna True se gravou."""
    if exists(key):
        return False
    put_bytes(key, json.dumps(obj, ensure_ascii=False).encode(), "application/json")
    return True


def get_json(key):
    return json.loads(s3().get_object(Bucket=C.S3_BUCKET, Key=key)["Body"].read())


def list_keys(prefix):
    for page in s3().get_paginator("list_objects_v2").paginate(Bucket=C.S3_BUCKET, Prefix=prefix):
        for o in page.get("Contents", []):
            yield o["Key"]


def list_prefixes(prefix):
    for page in s3().get_paginator("list_objects_v2").paginate(Bucket=C.S3_BUCKET, Prefix=prefix, Delimiter="/"):
        for p in page.get("CommonPrefixes", []):
            yield p["Prefix"]
