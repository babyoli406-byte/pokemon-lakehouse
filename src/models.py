from datetime import date, datetime
from typing import Literal, Optional
from pydantic import BaseModel, field_validator


class Colecao(BaseModel):
    group_id: int
    nome: str
    sigla: str
    data_lancamento: date
    responsavel: str


class Produto(BaseModel):
    product_id: int
    group_id: int
    nome: str
    tipo_produto: Literal["carta", "selado"]
    raridade: Optional[str] = None
    numero: Optional[str] = None
    image_url: Optional[str] = None
    url: Optional[str] = None


class PrecoDiario(BaseModel):
    data: date
    product_id: int
    group_id: int
    acabamento: str
    market_price: Optional[float] = None  # nulo != zero
    low_price: Optional[float] = None
    mid_price: Optional[float] = None
    high_price: Optional[float] = None
    moeda: str = "USD"
    fonte: str = "tcgplayer"
    chave_raw: str

    @field_validator("market_price", "low_price", "mid_price", "high_price")
    @classmethod
    def nao_negativo(cls, v):
        if v is not None and v < 0:
            raise ValueError("preço negativo")
        return v


class CambioDiario(BaseModel):
    data: date
    cotacao_compra: float
    cotacao_venda: float
    data_hora_cotacao: datetime
    boletim: Literal["Fechamento"]
    chave_raw: str

    @field_validator("cotacao_compra", "cotacao_venda")
    @classmethod
    def positiva(cls, v):
        if v <= 0:
            raise ValueError("cotação não positiva")
        return v


class CdiDiario(BaseModel):
    data: date
    taxa_dia: float  # % ao dia, como publicada
    chave_raw: str
