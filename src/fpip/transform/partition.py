"""Verificação e distribuição dos intermediários pela data real da coleta."""

import json
from collections import Counter, defaultdict
from contextlib import ExitStack
from dataclasses import dataclass
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

from fpip.errors import IntegrityError, SchemaError
from fpip.extract.manifest import Source
from fpip.extract.task import ANP_SCHEMA, ExtractionResult
from fpip.transform.normalize import (
    is_empty,
    parse_day,
    parse_price,
    partition_for,
    raw_fields,
)

REJECTED_SCHEMA = pa.schema(
    [
        pa.field(name, ANP_SCHEMA.field(name).type, nullable=False)
        for name in (
            "execucao",
            "origem",
            "snapshot",
            "membro",
            "ordinal",
            "fonte",
            "periodo_fonte",
        )
    ]
    + [
        pa.field("disposicao", pa.string(), nullable=False),
        pa.field("motivo_primario", pa.string(), nullable=False),
        pa.field("motivos", pa.list_(pa.string()), nullable=False),
    ],
    metadata={b"fpip.contract": b"CD-009/v1"},
)


@dataclass(frozen=True, slots=True)
class Partitioned:
    """Partições privadas, contagens estruturais e escala nominal da versão."""

    paths: dict[str, Path]
    by_snapshot: dict[str, Counter]
    references: dict[Source, int]
    decimal_scale: int


def _reject(row: dict, run_id: str, reason: str) -> dict:
    result = {name: row[name] for name in REJECTED_SCHEMA.names[:7]}
    if not isinstance(result["periodo_fonte"], str):
        result["periodo_fonte"] = json.dumps(
            result["periodo_fonte"], ensure_ascii=False, sort_keys=True
        )
    result.update(
        execucao=run_id,
        disposicao="REJEITADO",
        motivo_primario=reason,
        motivos=[reason],
    )
    return result


def _check_origin(
    row: dict, snapshot: str, run_id: str, source: str, ordinal: int, member: str | None
) -> None:
    identity = {"snapshot": snapshot, "membro": member, "ordinal": ordinal}
    if (
        row["snapshot"] != snapshot
        or type(row["ordinal"]) is not int
        or row["ordinal"] != ordinal
        or row["fonte"] != source
        or row["membro"] != member
        or row["origem"] != identity
        or row["execucao"] != run_id
    ):
        raise IntegrityError("Proveniência intermediária divergente.")


def _read_diagnostics(
    path: Path, result: ExtractionResult
) -> dict[str, dict[int, dict]]:
    malformed: dict[str, dict[int, dict]] = defaultdict(dict)
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            row = json.loads(line)
            snapshot, ordinal, member = row["snapshot"], row["ordinal"], row["membro"]
            if (
                row["reason"] != "invalid_record"
                or type(ordinal) is not int
                or not isinstance(member, str)
                or not member
                or ordinal < 2
                or ordinal in malformed[snapshot]
            ):
                raise IntegrityError("Diagnóstico estrutural inválido ou repetido.")
            _check_origin(row, snapshot, str(result.run_id), "ANP", ordinal, member)
            malformed[snapshot][ordinal] = row
    known = {f.snapshot for f in result.files if f.source is Source.ANP}
    if set(malformed) - known:
        raise IntegrityError("Diagnóstico sem snapshot ANP.")
    return malformed


def _verify_reference(path: Path, result: ExtractionResult, item) -> None:
    records = json.loads(path.read_text(encoding="utf-8"))
    if (
        not isinstance(records, list)
        or len(records) != item.records
        or item.malformed
        or item.empty
    ):
        raise IntegrityError("Contagem intermediária da referência inconsistente.")
    for ordinal, row in enumerate(records, 1):
        _check_origin(
            row, item.snapshot, str(result.run_id), item.source, ordinal, None
        )
        if not isinstance(row["registro"], dict):
            raise SchemaError("Envelope intermediário sem objeto de referência.")


def _write(writer: pq.ParquetWriter, rows: list[dict], schema: pa.Schema) -> None:
    if rows:
        writer.write_table(pa.Table.from_pylist(rows, schema=schema))


def distribute(
    extraction: ExtractionResult,
    paths: dict[str, Path],
    scratch: Path,
    rejected_path: Path,
    run_id: str,
    batch_size: int,
) -> Partitioned:
    """Ordena snapshots, reconcilia o contrato CD-004 e reparte sem reler originais."""
    buckets: dict[str, Path] = {}
    totals: dict[str, Counter] = {}
    references: Counter[Source] = Counter()
    scale = 0
    malformed = _read_diagnostics(paths["diagnostics.jsonl"], extraction)
    with ExitStack() as stack:
        rejected = stack.enter_context(pq.ParquetWriter(rejected_path, REJECTED_SCHEMA))
        writers = {}
        for item in sorted(extraction.files, key=lambda file: file.snapshot):
            path = paths[item.artifact]
            if item.source is not Source.ANP:
                _verify_reference(path, extraction, item)
                references[item.source] += item.records
                continue

            source = stack.enter_context(pq.ParquetFile(path))
            if not source.schema_arrow.equals(ANP_SCHEMA, check_metadata=True):
                raise SchemaError("Artefato ANP não corresponde ao schema CD-004.")
            if source.metadata.num_rows != item.records:
                raise IntegrityError("Contagem Parquet divergente do manifesto.")
            bad = malformed.get(item.snapshot, {})
            if len(bad) != item.malformed or any(
                n > item.logical_records + 1 for n in bad
            ):
                raise IntegrityError(
                    "Contagem de diagnósticos divergente do manifesto."
                )
            summary = totals[item.snapshot] = Counter(
                estruturais=item.records, largura_invalida=len(bad)
            )
            expected = (n for n in range(2, item.logical_records + 2) if n not in bad)
            member = None
            for audience in source.iter_batches(batch_size=batch_size):
                grouped: dict[str, list[dict]] = defaultdict(list)
                rejects = []
                for row in audience.to_pylist():
                    current_member = row["membro"]
                    if not isinstance(current_member, str) or not current_member:
                        raise SchemaError("Identidade ANP sem membro CSV.")
                    if member is None:
                        member = current_member
                    _check_origin(
                        row,
                        item.snapshot,
                        str(extraction.run_id),
                        "ANP",
                        next(expected),
                        member,
                    )
                    raw = raw_fields(row)
                    if not all(isinstance(value, str) for value in raw):
                        raise SchemaError("Campos de origem ANP devem preservar texto.")
                    summary["compra_ausente"] += not raw[13].strip()
                    summary["complemento_ausente"] += not raw[7].strip()
                    summary["bairro_ausente"] += not raw[8].strip()
                    if is_empty(raw):
                        summary["sem_conteudo"] += 1
                        rejects.append(_reject(row, run_id, "SEM_CONTEUDO"))
                        continue
                    price, _ = parse_price(raw[12])
                    if price is not None:
                        scale = max(scale, -price.as_tuple().exponent)
                    name = partition_for(parse_day(raw[11]))
                    grouped[name].append(row)
                for name, records in grouped.items():
                    if name not in writers:
                        buckets[name] = scratch / f"input-{name}.parquet"
                        writers[name] = stack.enter_context(
                            pq.ParquetWriter(buckets[name], ANP_SCHEMA)
                        )
                    _write(writers[name], records, ANP_SCHEMA)
                _write(rejected, rejects, REJECTED_SCHEMA)
            if (
                summary["sem_conteudo"] != item.empty
                or next(expected, None) is not None
            ):
                raise IntegrityError("Ordinais ou vazios divergentes do manifesto.")
            for row in sorted(bad.values(), key=lambda row: row["ordinal"]):
                if member is not None and row["membro"] != member:
                    raise IntegrityError("Diagnóstico estrutural de membro diferente.")
                _write(
                    rejected,
                    [_reject(row, run_id, "LARGURA_INVALIDA")],
                    REJECTED_SCHEMA,
                )

    if scale > 34:
        raise SchemaError("Escala nominal excede decimal128 com precisão 34.")
    return Partitioned(buckets, totals, dict(references), scale)
