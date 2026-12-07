"""Dimensão IBGE e busca geográfica determinística de cardinalidade N:1."""

import json
import unicodedata
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date
from functools import lru_cache
from importlib.resources import files

from fpip.errors import SchemaError
from fpip.transform.normalize import UFS, geographic_search

METHODS = ("LITERAL", "UNICODE", "CAIXA", "ESPACOS", "ACENTUACAO")
Branch = tuple[int, str, str, int, str, str]


@dataclass(frozen=True, slots=True)
class GeoMatch:
    """Resultado único de uma busca, inclusive quando não há dimensão atribuída."""

    status: str
    code: str | None = None
    method: str | None = None


def _variants(name: str, uf: str) -> tuple[tuple[str, str], ...]:
    nfc = unicodedata.normalize("NFC", name)
    folded = nfc.casefold()
    spaces = " ".join(folded.split())
    canonical = geographic_search(name) or ""
    return (
        (name, uf),
        (nfc, unicodedata.normalize("NFC", uf)),
        (folded, uf.casefold()),
        (spaces, " ".join(uf.casefold().split())),
        (canonical, uf.strip().casefold()),
    )


def _branch(record: dict, outer: str, inner: str) -> tuple[Branch | None, str | None]:
    parent = record.get(outer) or {}
    middle = parent.get(inner) or {}
    uf = middle.get("UF") or {}
    region = uf.get("regiao") or {}
    sigla = uf.get("sigla")
    known_uf = sigla if isinstance(sigla, str) and sigla in UFS else None
    values = (
        uf.get("id"),
        known_uf,
        uf.get("nome"),
        region.get("id"),
        region.get("sigla"),
        region.get("nome"),
    )
    if (
        type(values[0]) is not int
        or type(values[3]) is not int
        or not all(
            isinstance(values[i], str) and values[i].strip() for i in (1, 2, 4, 5)
        )
    ):
        return None, known_uf
    return values, known_uf


def _cadastre_date(record: dict) -> date | None:
    period = record.get("periodo_fonte")
    if not isinstance(period, dict) or not period.get("observed_on"):
        return None
    try:
        return date.fromisoformat(period["observed_on"])
    except (ValueError, TypeError) as error:
        raise SchemaError("Data do cadastro IBGE inválida no envelope.") from error


class Geography:
    """Resolve o cadastro presente e mantém evidências de conflitos e de aliases."""

    def __init__(self, records: list[dict]) -> None:
        """Constrói os índices por nome e UF e verifica as chaves da dimensão."""
        self.rows: dict[tuple[str, str], dict] = {}
        self.indexes = tuple(defaultdict(set) for _ in METHODS)
        self.conflicts: set[tuple[str, str]] = set()
        candidates = defaultdict(list)
        for envelope in records:
            record = envelope["registro"]
            identifier, name = record.get("id"), record.get("nome")
            if (
                type(identifier) is not int
                or not 1_000_000 <= identifier <= 9_999_999
                or not isinstance(name, str)
                or not name.strip()
            ):
                raise SchemaError("Identidade municipal IBGE inválida.")
            candidates[envelope["snapshot"], str(identifier)].append(envelope)

        for (snapshot, code), entries in sorted(candidates.items()):
            self._register(snapshot, code, entries)

        self.alias_table = json.loads(
            files(__package__).joinpath("aliases.json").read_text(encoding="utf-8")
        )
        self.aliases = {
            (row["municipio_anp"], row["uf"]): row
            for row in self.alias_table["aliases"]
        }
        self.collisions = {
            name: sum(len(codes) > 1 for codes in index.values())
            for name, index in zip(METHODS, self.indexes, strict=True)
        }
        self.resolve = lru_cache(maxsize=16_384)(self._resolve)

    def _register(self, snapshot: str, code: str, entries: list[dict]) -> None:
        reasons = []
        states = set()
        for envelope in entries:
            record = envelope["registro"]
            principal, p_uf = _branch(record, "microrregiao", "mesorregiao")
            alternate, a_uf = _branch(record, "regiao-imediata", "regiao-intermediaria")
            states.update((record["nome"], uf) for uf in (p_uf, a_uf) if uf)
            if principal and alternate and principal != alternate:
                reasons.append("IBGE_HIERARQUIA_DIVERGENTE")
            if not principal and not alternate:
                reasons.append("IBGE_HIERARQUIA_INDISPONIVEL")
        if len(entries) != 1:
            reasons.append("IBGE_CODIGO_DUPLICADO")
        row = entries[0]
        cadastre = _cadastre_date(row)
        conflict = bool(reasons)
        if cadastre is None:
            reasons.append("IBGE_DATA_CADASTRO_AUSENTE")
        branch = None if conflict else principal or alternate
        uf_id, uf, uf_name, reg_id, region, region_name = branch or (None,) * 6
        name = row["registro"]["nome"] if len(entries) == 1 else None
        key = (snapshot, code)
        self.rows[key] = {
            "snapshot_ibge": snapshot,
            "data_cadastro": cadastre,
            "cod_municipio": code,
            "nome_ibge": name,
            "uf_id": str(uf_id) if branch else None,
            "uf": uf,
            "uf_nome": uf_name,
            "regiao_id": str(reg_id) if branch else None,
            "regiao": region,
            "regiao_nome": region_name,
            "ramo": ("PRINCIPAL" if principal else "ALTERNATIVO") if branch else None,
            "municipio_busca": geographic_search(name) if name else None,
            "uf_busca": uf,
            "motivos": list(dict.fromkeys(reasons)),
            "origens_referencia": [item["origem"] for item in entries],
        }
        if conflict:
            self.conflicts.update(
                _variants(label, sigla)[-1] for label, sigla in states
            )
        else:
            for index, variant in zip(self.indexes, _variants(name, uf), strict=True):
                index[variant].add(key)

    def _resolve(
        self, name: str, uf: str, *, alias: bool = True
    ) -> tuple[GeoMatch, tuple[str, str] | None]:
        """Retorna o estado e a chave composta da dimensão sem multiplicar linhas."""
        if not name.strip() or not uf.isascii() or uf.strip().upper() not in UFS:
            return GeoMatch("INCOMPLETO"), None
        variants = _variants(name, uf)
        canonical = variants[-1]
        if canonical in self.conflicts:
            return GeoMatch("CONFLITO_REFERENCIA"), None
        if len(self.indexes[-1].get(canonical, ())) > 1:
            return GeoMatch("AMBIGUO"), None

        found, method = None, None
        for label, index, variant in zip(METHODS, self.indexes, variants, strict=True):
            matches = index.get(variant, ())
            if len(matches) == 1:
                found, method = next(iter(matches)), label
                break

        override = self.aliases.get((name, uf)) if alias else None
        if override is not None:
            keys = self.indexes[0].get((override["nome_ibge"], uf), ())
            targets = [key for key in keys if key[1] == override["cod_municipio"]]
            target_key = _variants(override["nome_ibge"], uf)[-1]
            if target_key in self.conflicts:
                return GeoMatch("CONFLITO_REFERENCIA"), None
            if (
                len(self.indexes[-1].get(target_key, ())) > 1
                or (keys and not targets)
                or (found and (not targets or found != targets[0]))
            ):
                return GeoMatch("AMBIGUO"), None
            if not targets:
                return GeoMatch("CONFLITO_REFERENCIA"), None
            if not found:
                found, method = targets[0], "ALIAS_DOCUMENTAL"

        if found is None:
            return GeoMatch("AUSENTE"), None
        return GeoMatch("UNICO", found[1], method), found

    def metrics(self) -> dict:
        """Resume dimensões resolvidas e diagnósticos do cadastro."""
        return {
            "dimensao": len(self.rows),
            "resolvidas": sum(row["ramo"] is not None for row in self.rows.values()),
            "ramos": dict(
                Counter(row["ramo"] or "SEM_RESOLUCAO" for row in self.rows.values())
            ),
            "motivos_referencia": dict(
                Counter(
                    reason for row in self.rows.values() for reason in row["motivos"]
                )
            ),
            "colisoes": self.collisions,
        }
