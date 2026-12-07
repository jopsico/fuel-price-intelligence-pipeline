"""Normalização de campos ANP sem substituir a representação de origem."""

import re
import unicodedata
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from functools import lru_cache

from fpip.extract.readers import ANP_HEADER

PRODUCTS = frozenset(
    {"DIESEL", "DIESEL S10", "ETANOL", "GASOLINA", "GASOLINA ADITIVADA", "GNV"}
)
UNITS = {"r$ / litro": "BRL/L", "r$ / m3": "BRL/m³", "r$ / m³": "BRL/m³"}
UFS = frozenset(
    "AC AL AP AM BA CE DF ES GO MA MT MS MG PA PB PR PE PI RJ RN RS RO RR SC SP SE TO".split()
)
CNPJ = re.compile(r"\A(?:[0-9]{14}|[0-9]{2}\.[0-9]{3}\.[0-9]{3}/[0-9]{4}-[0-9]{2})\Z")
CEP = re.compile(r"(?:[0-9]{8}|[0-9]{5}-[0-9]{3})")
PRICE = re.compile(r"[+-]?[0-9]+(?:,[0-9]+)?")
DATE = re.compile(r"([0-9]{2})/([0-9]{2})/([0-9]{4})")
BusinessKey = tuple[str, str, date, str]


@lru_cache(maxsize=16384)
def normalize_cnpj(raw: str) -> tuple[str | None, str]:
    """Retorna a sequência textual e seu estado de formato ou DV."""
    raw = raw.strip()
    if not raw:
        return None, "CNPJ_AUSENTE"
    if not CNPJ.match(raw):
        return None, "CNPJ_FORMATO_INVALIDO"
    value = raw.translate(str.maketrans("", "", "./-"))
    if len(set(value)) == 1:
        return value, "CNPJ_DV_INVALIDO"
    digits = tuple(map(int, value))
    for prefix, weights in (
        (digits[:12], (5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2)),
        (digits[:13], (6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2)),
    ):
        rest = sum(a * b for a, b in zip(prefix, weights, strict=True)) % 11
        if digits[len(prefix)] != (0 if rest < 2 else 11 - rest):
            return value, "CNPJ_DV_INVALIDO"
    return value, "VALIDO"


@lru_cache(maxsize=32768)
def normalize_cep(raw: str) -> tuple[str | None, str]:
    """Preserva CEP e zeros quando o formato é reconhecido."""
    value = raw.strip()
    if not value:
        return None, "CEP_AUSENTE"
    if not CEP.fullmatch(value):
        return None, "CEP_FORMATO_INVALIDO"
    return value.replace("-", ""), "VALIDO"


@lru_cache(maxsize=4096)
def parse_day(raw: str) -> date | None:
    """Interpreta somente a data civil no formato brasileiro contratado."""
    match = DATE.fullmatch(raw.strip())
    if match is not None:
        day, month, year = map(int, match.groups())
        try:
            return date(year, month, day)
        except ValueError:
            pass
    return None


@lru_cache(maxsize=4096)
def parse_price(raw: str) -> tuple[Decimal | None, str]:
    """Lê o decimal em texto, diagnosticando cada classe inválida."""
    value = raw.strip()
    if not value:
        return None, "VENDA_AUSENTE"
    if not PRICE.fullmatch(value):
        return None, "VENDA_INVALIDA"
    number = Decimal(value.replace(",", "."))
    if number == 0:
        return None, "VENDA_ZERO"
    if number < 0:
        return None, "VENDA_NEGATIVA"
    return number, "VALIDO"


@lru_cache(maxsize=4096)
def geographic_search(raw: str) -> str | None:
    """Prepara uma chave textual de busca RB-007, conservando pontuação."""
    text = " ".join(unicodedata.normalize("NFC", raw).casefold().split())
    search = "".join(
        c for c in unicodedata.normalize("NFD", text) if not unicodedata.combining(c)
    )
    return search or None


@lru_cache(maxsize=256)
def product_unit(
    raw_product: str, raw_unit: str
) -> tuple[str | None, str | None, tuple[str, ...]]:
    """Mapeia apenas rótulos e combinações previstos em RB-009."""
    product = " ".join(raw_product.upper().split())
    unit_label = " ".join(raw_unit.casefold().split())
    unit = UNITS.get(unit_label)
    issues = []
    if product not in PRODUCTS:
        issues.append("PRODUTO_DESCONHECIDO" if product else "PRODUTO_AUSENTE")
        product = None
    if unit is None:
        issues.append("UNIDADE_DESCONHECIDA" if unit_label else "UNIDADE_AUSENTE")
    elif product and unit != ("BRL/m³" if product == "GNV" else "BRL/L"):
        issues.append("UNIDADE_INCOMPATIVEL")
    return product, unit, tuple(issues)


def is_empty(raw: tuple[str, ...]) -> bool:
    """Reconhece branco completo antes de qualquer outro diagnóstico."""
    return not any(value.strip() for value in raw)


def partition_for(day: date | None) -> str:
    """Determina o semestre da coleta, independentemente do arquivo original."""
    return f"{day.year:04d}-{1 if day.month <= 6 else 2}" if day else "sem-data"


@dataclass(frozen=True, slots=True)
class NormalizedFields:
    """Valores canônicos e motivos por campo."""

    cnpj: str | None
    cnpj_status: str
    cep: str | None
    cep_status: str
    product: str | None
    unit: str | None
    day: date | None
    price: Decimal | None
    brand: str | None
    municipality: str | None
    uf: str | None
    key: BusinessKey | None
    issues: tuple[str, ...]


def normalize_row(raw: tuple[str, ...], start: date, end: date) -> NormalizedFields:
    """Aplica apenas as regras intrínsecas ao registro da ANP."""
    cnpj, cnpj_status = normalize_cnpj(raw[4])
    cep, cep_status = normalize_cep(raw[9])
    product, unit, domain = product_unit(raw[10], raw[14])
    day = parse_day(raw[11])
    price, price_status = parse_price(raw[12])
    brand = raw[15] if raw[15].strip() else None
    municipality = geographic_search(raw[2])
    uf_label = raw[1].strip()
    uf = uf_label.upper() if uf_label.isascii() and uf_label.upper() in UFS else None
    issues = [
        status
        for status in (cnpj_status, cep_status, price_status)
        if status != "VALIDO"
    ]
    issues.extend(domain)
    if day is None:
        issues.append("DATA_INVALIDA" if raw[11].strip() else "DATA_AUSENTE")
    elif not start <= day.replace(day=1) <= end:
        issues.append("DATA_FORA_RECORTE")
    if not uf:
        issues.append("UF_INVALIDA" if raw[1].strip() else "UF_AUSENTE")
    if not municipality:
        issues.append("MUNICIPIO_AUSENTE")
    if brand is None:
        issues.append("BANDEIRA_AUSENTE")
    if raw[13].strip():
        issues.append("COMPRA_PREENCHIDA")
    key = None
    if cnpj_status == "VALIDO" and cnpj and product and day and unit and not domain:
        key = (cnpj, product, day, unit)
    return NormalizedFields(
        cnpj,
        cnpj_status,
        cep,
        cep_status,
        product,
        unit,
        day,
        price,
        brand,
        municipality,
        uf,
        key,
        tuple(issues),
    )


def raw_fields(row: dict) -> tuple[str, ...]:
    """Projeta as células originais na ordem do contrato CD-004."""
    return tuple(row[name] for name in ANP_HEADER)
