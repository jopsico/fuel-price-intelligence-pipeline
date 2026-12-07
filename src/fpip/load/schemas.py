"""Representação textual e verificação dos contratos finais."""

import csv
from datetime import date
from decimal import Decimal
from pathlib import Path

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

from fpip.errors import IntegrityError
from fpip.transform.analytics import PRODUCTS
from fpip.transform.indicators import PRICE_KEYS
from fpip.transform.integration import CD008, _matches_schema, integrated_schema
from fpip.transform.pairs import PAIR_KEYS

CSV_KEYS = {
    "DP-02": (*PRICE_KEYS, "ponderacao"),
    "DP-03": (*PRICE_KEYS, "bandeira", "ponderacao"),
    "DP-04": (*PAIR_KEYS, "produto_numerador", "produto_denominador"),
}
HISTORY_FIELDS = (
    "origem",
    "representante",
    "origens_grupo",
    "chave_negocio",
    "cnpj",
    "produto_original",
    "unidade_original",
    "dia",
    "mes",
    "produto",
    "unidade",
    "venda",
    "taxa",
    "base",
    "fator",
    "venda_real",
    "municipio_original",
    "uf_original",
    "cod_municipio",
    "nome_ibge",
    "uf",
    "regiao",
    "bandeira",
    "estado_geo",
    "metodo_geo",
    "ramo",
    "estado_tempo",
    "elegibilidades",
    "disposicao",
    "motivos",
    "sinal_iqr",
    "snapshot_ibge",
    "snapshot_bcb",
    "data_cadastro",
    "execucao",
    "contribuinte_preco",
    "atributos_divergentes",
)
NULL = r"\N"


def encode(value) -> str:
    """Conserva escala decimal, texto literal e nulo distinguível."""
    if value is None:
        return NULL
    if isinstance(value, Decimal):
        return format(value, "f")
    if isinstance(value, bool):
        return "true" if value else "false"
    return (
        "\\" + value
        if isinstance(value, str) and value.startswith("\\")
        else str(value)
    )


def decode(value: str, field: pa.Field):
    """Reimporta usando o tipo declarado e valida a representação canônica."""
    kind = field.type
    if value == NULL:
        if not field.nullable:
            raise IntegrityError("Campo obrigatório nulo no CSV.")
        return None
    if pa.types.is_string(kind):
        result = value[1:] if value.startswith("\\\\") else value
    elif pa.types.is_decimal(kind):
        result = Decimal(value)
        if not result.is_finite() or result.as_tuple().exponent != -kind.scale:
            raise IntegrityError("Escala decimal inesperada no CSV.")
    elif pa.types.is_integer(kind):
        result = int(value)
    elif pa.types.is_boolean(kind):
        if value not in ("true", "false"):
            raise IntegrityError("Booleano incompatível no CSV.")
        result = value == "true"
    else:
        result = date.fromisoformat(value)
    if encode(result) != value:
        raise IntegrityError("Representação incompatível no CSV.")
    return result


def _rows(source):
    for batch in source.iter_batches():
        yield from batch.to_pylist()


def write_csv(source: Path, target: Path, family: str, run: str) -> int:
    """Grava CSV e verifica todas as linhas reimportadas contra o Parquet."""
    schema = PRODUCTS[family][1]
    fields = schema.names
    with pq.ParquetFile(source) as data:
        if not _matches_schema(data.schema_arrow, schema):
            raise IntegrityError("Schema analítico incompatível.")
        previous = None
        with target.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.writer(stream, quoting=csv.QUOTE_ALL, lineterminator="\r\n")
            writer.writerow(fields)
            for row in _rows(data):
                key = tuple(row[name] for name in CSV_KEYS[family])
                if row["execucao"] != run or (previous is not None and key <= previous):
                    raise IntegrityError(
                        "Chave analítica repetida, fora de ordem ou de outra execução."
                    )
                writer.writerow(encode(row[name]) for name in fields)
                previous = key
        with target.open(newline="", encoding="utf-8") as stream:
            reader = csv.reader(stream, strict=True)
            if next(reader) != fields:
                raise IntegrityError("Cabeçalho CSV incompatível.")
            for cells, expected in zip(reader, _rows(data), strict=True):
                actual = {
                    field.name: decode(cell, field)
                    for cell, field in zip(cells, schema, strict=True)
                }
                if actual != expected:
                    raise IntegrityError("CSV reimportado difere da origem canônica.")
        return data.metadata.num_rows


def write_history(source: Path, target: Path, run: str) -> tuple[int, int]:
    """Reúne cópias equivalentes no representante e preserva conflitos."""
    with pq.ParquetFile(source) as data:
        schema = data.schema_arrow
        expected = integrated_schema(
            schema.field("venda").type.scale, schema.field("taxa").type.scale
        )
        if (
            not _matches_schema(schema, expected)
            or schema.metadata[b"fpip.contract"].decode() != CD008
        ):
            raise IntegrityError("Schema integrado incompatível.")
        canonical = data.read()
    include = pc.invert(
        pc.is_in(
            canonical["disposicao"],
            value_set=pa.array(["DUPLICATA_EXATA", "REPETICAO_NORMALIZADA"]),
        )
    )
    table = (
        canonical.filter(include)
        .sort_by(
            [
                ("snapshot", "ascending"),
                ("ordinal", "ascending"),
                ("membro", "ascending"),
            ]
        )
        .select(HISTORY_FIELDS)
        .replace_schema_metadata({b"fpip.contract": b"CD-008/v1"})
    )
    if table.num_rows and pc.unique(table["execucao"]).to_pylist() != [run]:
        raise IntegrityError("Histórico pertence a outra execução.")
    pq.write_table(table, target)
    restored = pq.read_table(target)
    if not (_matches_schema(restored.schema, table.schema) and restored.equals(table)):
        raise IntegrityError("Histórico reimportado difere da origem canônica.")
    return table.num_rows, canonical.num_rows
