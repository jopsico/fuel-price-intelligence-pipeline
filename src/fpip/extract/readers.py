"""Leitores estruturais das três fontes, sem transformação de conteúdo."""

import codecs
import csv
import io
import json
import re
from collections.abc import Iterator
from datetime import datetime
from typing import BinaryIO
from zipfile import BadZipFile, ZipFile
from zlib import error as ZlibError

from fpip.errors import IntegrityError, ParseError, SchemaError
from fpip.extract.manifest import Snapshot, Source

ANP_HEADER = (
    "Regiao - Sigla",
    "Estado - Sigla",
    "Municipio",
    "Revenda",
    "CNPJ da Revenda",
    "Nome da Rua",
    "Numero Rua",
    "Complemento",
    "Bairro",
    "Cep",
    "Produto",
    "Data da Coleta",
    "Valor de Venda",
    "Valor de Compra",
    "Unidade de Medida",
    "Bandeira",
)


def read_anp(stream: BinaryIO, snapshot: Snapshot) -> Iterator[list[str]]:
    """Lê registros lógicos, preservando strings e multiline entre aspas."""
    member = snapshot.member
    if member is None:
        raise SchemaError("Manifesto ANP sem membro CSV.")
    try:
        with ZipFile(stream) as archive:
            infos = archive.infolist()
            if len(infos) != 1 or infos[0].is_dir() or infos[0].filename != member.name:
                raise IntegrityError("ZIP com membros inesperados.")
            info = infos[0]
            if (info.file_size, info.CRC) != (member.size, member.crc):
                raise IntegrityError("Metadados do membro ZIP divergentes.")
            with io.BufferedReader(archive.open(info)) as binary:
                if not binary.peek(3).startswith(codecs.BOM_UTF8):
                    raise SchemaError("CSV ANP deve usar UTF-8 com BOM.")
                with io.TextIOWrapper(binary, encoding="utf-8-sig", newline="") as text:
                    reader = csv.reader(text, delimiter=";", strict=True)
                    if tuple(next(reader, ())) != ANP_HEADER:
                        raise SchemaError("Cabeçalho ANP incompatível.")
                    yield from reader
    except (
        BadZipFile,
        EOFError,
        ZlibError,
        NotImplementedError,
        RuntimeError,
    ) as error:
        raise IntegrityError("ZIP inválido ou membro sem integridade.") from error
    except (UnicodeError, csv.Error) as error:
        raise ParseError(
            "Não foi possível delimitar ou decodificar o registro CSV."
        ) from error


def _json_object(pairs: list[tuple[str, object]]) -> dict:
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Chave JSON duplicada.")
    return result


def _invalid_constant(_: str) -> None:
    raise ValueError("Constante JSON inválida.")


def _identity(obj: object) -> bool:
    return (
        isinstance(obj, dict)
        and type(obj.get("id")) is int
        and obj["id"] > 0
        and isinstance(obj.get("nome"), str)
        and bool(obj["nome"].strip())
    )


def _valid_uf(uf: object) -> bool:
    if not _identity(uf):
        return False
    region = uf.get("regiao")
    return _identity(region) and all(
        isinstance(item.get("sigla"), str) and bool(item["sigla"].strip())
        for item in (uf, region)
    )


def _check_ibge(record: dict) -> None:
    if not _identity(record):
        raise SchemaError("IBGE: identificação municipal inválida.")
    available = False
    for branch, parent in (
        ("microrregiao", "mesorregiao"),
        ("regiao-imediata", "regiao-intermediaria"),
    ):
        node = record.get(branch)
        if node is None:
            continue
        sub = node.get(parent) if isinstance(node, dict) else None
        if not isinstance(sub, dict) or not _valid_uf(sub.get("UF")):
            raise SchemaError("IBGE: ramo geográfico presente com estrutura inválida.")
        available = True
    if not available:
        raise SchemaError("IBGE: nenhum ramo geográfico disponível.")


def _check_bcb(record: dict) -> None:
    date = record.get("data")
    rate = record.get("valor")
    if not isinstance(date, str) or not re.fullmatch(r"01/\d{2}/\d{4}", date):
        raise SchemaError("BCB: data estruturalmente inválida.")
    try:
        datetime.strptime(date, "%d/%m/%Y")
    except ValueError as error:
        raise SchemaError("BCB: data de calendário inválida.") from error
    if not isinstance(rate, str) or not re.fullmatch(r"[+-]?[0-9]+(?:\.[0-9]+)?", rate):
        raise SchemaError("BCB: taxa deve ser texto decimal.")


def read_reference(stream: BinaryIO, source: Source) -> Iterator[dict]:
    """Lê e valida objetos das referências, mantendo sua estrutura original."""
    try:
        records = json.loads(
            stream.read().decode("utf-8-sig"),
            object_pairs_hook=_json_object,
            parse_constant=_invalid_constant,
        )
    except (ValueError, RecursionError) as error:
        raise ParseError("Referência JSON inválida.") from error
    if not isinstance(records, list):
        raise SchemaError("Referência JSON deve conter um array de objetos.")
    check = _check_ibge if source is Source.IBGE else _check_bcb
    for record in records:
        if not isinstance(record, dict):
            raise SchemaError("Registro de referência deve ser um objeto JSON.")
        check(record)
        yield record
