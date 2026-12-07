"""Materialização atômica dos artefatos intermediários da extração."""

import hashlib
import json
from dataclasses import asdict, dataclass
from itertools import batched
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import BinaryIO, TextIO

import pyarrow as pa
import pyarrow.parquet as pq

from fpip.config import Config
from fpip.core import Artifact, ExtractedBatchSet, RunContext, Stage, Task
from fpip.errors import PersistenceError, ValidationIssue
from fpip.extract.manifest import Snapshot, Source, load_manifest
from fpip.extract.readers import ANP_HEADER, read_anp, read_reference
from fpip.extract.transport import Transport, make_transport
from fpip.pipeline import execute_task

SCHEMA_VERSION = "CD-004/v1"
ORIGIN = pa.struct(
    [
        pa.field("snapshot", pa.string(), nullable=False),
        pa.field("membro", pa.string()),
        pa.field("ordinal", pa.int64(), nullable=False),
    ]
)
ANP_SCHEMA = pa.schema(
    [pa.field(name, pa.string(), nullable=False) for name in ANP_HEADER]
    + [
        pa.field("snapshot", pa.string(), nullable=False),
        pa.field("membro", pa.string(), nullable=False),
        pa.field("ordinal", pa.int64(), nullable=False),
        pa.field("origem", ORIGIN, nullable=False),
        pa.field("execucao", pa.string(), nullable=False),
        pa.field("fonte", pa.string(), nullable=False),
        pa.field("periodo_fonte", pa.string(), nullable=False),
    ],
    metadata={b"fpip.contract": SCHEMA_VERSION.encode()},
)


@dataclass(frozen=True, slots=True)
class FileSummary:
    """Contagens e proveniência de um arquivo verificado."""

    source: Source
    path: str
    snapshot: str
    original_bytes: int
    artifact: str
    artifact_bytes: int
    logical_records: int
    records: int
    empty: int
    malformed: int
    batches: int


@dataclass(frozen=True, slots=True, kw_only=True)
class ExtractionResult(ExtractedBatchSet):
    """Resultado tipado que pode ser consumido pela futura transformação."""

    directory: Path
    files: tuple[FileSummary, ...]


def _artifact(path: Path, schema: str) -> Artifact:
    with path.open("rb") as stream:
        return Artifact(
            Path(path.name), hashlib.file_digest(stream, "sha256").hexdigest(), schema
        )


def _write_batch(
    writer: pq.ParquetWriter,
    result: list[tuple[int, list[str]]],
    item: Snapshot,
    member: str,
    run_id: str,
) -> None:
    ordinals, rows = zip(*result, strict=True)
    values = [pa.array(column, type=pa.string()) for column in zip(*rows, strict=True)]
    count = len(result)
    digest = pa.repeat(item.sha256, count)
    members = pa.repeat(member, count)
    indices = pa.array(ordinals, type=pa.int64())
    origin = pa.StructArray.from_arrays([digest, members, indices], fields=list(ORIGIN))
    writer.write_batch(
        pa.RecordBatch.from_arrays(
            values
            + [
                digest,
                members,
                indices,
                origin,
                pa.repeat(run_id, count),
                pa.repeat(item.source.value, count),
                pa.repeat(item.period, count),
            ],
            schema=ANP_SCHEMA,
        )
    )


def _origin(item: Snapshot, member: str | None, ordinal: int, run_id: str) -> dict:
    identity = {"snapshot": item.sha256, "membro": member, "ordinal": ordinal}
    return {
        **identity,
        "origem": identity,
        "execucao": run_id,
        "fonte": item.source,
        "periodo_fonte": json.loads(item.period),
    }


def _write_anp(
    stream: BinaryIO,
    item: Snapshot,
    target: Path,
    diagnostic: TextIO,
    run_id: str,
    batch_size: int,
) -> tuple[int, int, int, int, int]:
    assert item.member is not None
    member = item.member.name
    logical = count = empty = malformed = batches = 0
    with pq.ParquetWriter(target, ANP_SCHEMA) as writer:
        for batch in batched(
            enumerate(read_anp(stream, item), 2), batch_size, strict=False
        ):
            valid = []
            for ordinal, row in batch:
                logical += 1
                if len(row) != len(ANP_HEADER):
                    malformed += 1
                    record = _origin(item, member, ordinal, run_id)
                    record.update(reason=ValidationIssue.INVALID_RECORD, width=len(row))
                    diagnostic.write(json.dumps(record, ensure_ascii=False) + "\n")
                    continue
                valid.append((ordinal, row))
                empty += int(not any(value.strip() for value in row))
            if valid:
                _write_batch(writer, valid, item, member, run_id)
                count += len(valid)
                batches += 1
    return logical, count, empty, malformed, batches


def _write_reference(
    stream: BinaryIO,
    item: Snapshot,
    target: Path,
    run_id: str,
) -> tuple[int, int, int, int, int]:
    count = 0
    with target.open("w", encoding="utf-8", newline="\n") as output:
        output.write("[\n")
        for ordinal, record in enumerate(read_reference(stream, item.source), 1):
            if count:
                output.write(",\n")
            envelope = _origin(item, None, ordinal, run_id)
            envelope["registro"] = record
            output.write(json.dumps(envelope, ensure_ascii=False, allow_nan=False))
            count += 1
        output.write("\n]\n")
    return count, count, 0, 0, int(count > 0)


class ExtractTask(Task[Config, ExtractionResult]):
    """Verifica snapshots, extrai registros e publica um conjunto completo e privado."""

    def __init__(self, transport: Transport, *, batch_size: int = 50_000) -> None:
        """Recebe uma estratégia explícita e um tamanho de lote positivo."""
        if type(batch_size) is not int or batch_size <= 0:
            raise ValueError("Tamanho de lote deve ser inteiro positivo.")
        self.transport = transport
        self.batch_size = batch_size

    def execute(self, context: RunContext, value: Config) -> ExtractionResult:
        """Mantém uma tentativa parcial isolada até todas as fontes passarem."""
        items = load_manifest(value.manifest)
        run_id = str(context.run_id)
        directory = value.output_dir / f"extraction-{run_id}"
        try:
            value.output_dir.mkdir(parents=True, exist_ok=True)
            if directory.exists():
                raise PersistenceError("Diretório da extração já existe.")
            with TemporaryDirectory(
                dir=value.output_dir, prefix=".extract-"
            ) as scratch:
                staging = Path(scratch) / "complete"
                staging.mkdir()
                result = self._materialize(context, items, directory, staging)
                staging.rename(directory)
                return result
        except (OSError, pa.ArrowException) as error:
            raise PersistenceError(
                "Falha ao materializar os artefatos intermediários."
            ) from error

    def _materialize(
        self,
        context: RunContext,
        items: tuple[Snapshot, ...],
        directory: Path,
        staging: Path,
    ) -> ExtractionResult:
        run_id = str(context.run_id)
        files, artifacts = [], []
        diagnostics = staging / "diagnostics.jsonl"
        with diagnostics.open("w", encoding="utf-8", newline="\n") as log:
            for index, item in enumerate(items, 1):
                anp = item.source is Source.ANP
                extension = "parquet" if anp else "json"
                target = staging / f"{index:03}-{item.source.lower()}.{extension}"
                with self.transport.open(item) as stream:
                    if anp:
                        counts = _write_anp(
                            stream, item, target, log, run_id, self.batch_size
                        )
                    else:
                        counts = _write_reference(stream, item, target, run_id)
                files.append(
                    FileSummary(
                        item.source,
                        item.path.as_posix(),
                        item.sha256,
                        item.size,
                        target.name,
                        target.stat().st_size,
                        *counts,
                    )
                )
                artifacts.append(_artifact(target, SCHEMA_VERSION))
        artifacts.append(_artifact(diagnostics, "extraction-diagnostics/v1"))
        count = sum(file.records for file in files)
        issues = sum(file.malformed for file in files)
        metadata = staging / "extraction.json"
        metadata.write_text(
            json.dumps(
                {
                    "schema": SCHEMA_VERSION,
                    "run_id": run_id,
                    "files": [asdict(file) for file in files],
                    "records": count,
                    "academic_minimum_met": count >= 10_000,
                    "artifacts": [
                        {
                            "path": item.path.as_posix(),
                            "sha256": item.sha256,
                            "schema": item.schema,
                        }
                        for item in artifacts
                    ],
                },
                ensure_ascii=False,
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
        artifacts.append(_artifact(metadata, "extraction-manifest/v1"))
        return ExtractionResult(
            context.run_id,
            count,
            tuple(artifacts),
            (ValidationIssue.INVALID_RECORD,) * issues,
            directory=directory,
            files=tuple(files),
        )


def run_extraction(config: Config) -> ExtractionResult:
    """Executa somente extração pela trilha de eventos já estabelecida."""
    from fpip.config import Mode
    from fpip.errors import ConfigError
    from fpip.events import EventLog

    if config.mode is not Mode.LOCAL:
        raise ConfigError("A extração desta fase exige snapshots locais.")
    context = RunContext(config, EventLog(config.log_dir, config.log_level))
    task = ExtractTask(make_transport(config.mode, config))
    with context.events:
        return execute_task(context, Stage.EXTRACT, task, config, ExtractionResult)
