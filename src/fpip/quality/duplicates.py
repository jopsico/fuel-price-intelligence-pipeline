"""Comparação global após distribuição pela data real da coleta."""

import hashlib
import json
from collections import defaultdict
from dataclasses import dataclass

from fpip.errors import IntegrityError
from fpip.quality.eligibility import Disposition, Origin
from fpip.transform.normalize import (
    BusinessKey,
    NormalizedFields,
    geographic_search,
    normalize_cep,
)


@dataclass(frozen=True, slots=True)
class Candidate:
    """Identidade, tupla literal e medida de um representante exato."""

    origin: Origin
    raw: tuple[str, ...]
    measure: object


def _descriptions(raw: tuple[str, ...]) -> dict:
    cep, status = normalize_cep(raw[9])
    return dict(
        regiao=raw[0].strip().upper(),
        uf=raw[1].strip().upper(),
        municipio=geographic_search(raw[2]),
        revenda=raw[3].strip(),
        logradouro=raw[5].strip(),
        numero=raw[6].strip(),
        complemento=raw[7].strip(),
        bairro=raw[8].strip(),
        cep=cep if status == "VALIDO" else raw[9].strip(),
        bandeira=raw[15],
        compra=raw[13].strip(),
    )


class PartitionIndex:
    """Indexa origens em ordem estável, reunindo lotes e arquivos."""

    def __init__(self) -> None:
        """Prepara índices literais e de chave de negócio."""
        self.literal: dict[bytes, Candidate] = {}
        self.by_key: dict[BusinessKey, Candidate] = {}
        self.groups: dict[BusinessKey, list[Candidate]] = defaultdict(list)
        self.exact_copies: dict[Origin, Origin] = {}

    def add(
        self, origin: Origin, raw: tuple[str, ...], fields: NormalizedFields
    ) -> None:
        """Indexa uma origem com conteúdo em ordem DEC040."""
        digest = hashlib.sha256(
            json.dumps(raw, ensure_ascii=False, separators=(",", ":")).encode()
        ).digest()
        first = self.literal.get(digest)
        if first is not None:
            if first.raw != raw:
                raise IntegrityError("Colisão no índice de igualdade literal.")
            self.exact_copies[origin] = first.origin
            return
        measure = fields.price
        if measure is None:
            measure = (
                next(x for x in fields.issues if x.startswith("VENDA_")),
                raw[12].strip(),
            )
        candidate = Candidate(origin, raw, measure)
        self.literal[digest] = candidate
        if fields.key is not None:
            previous = self.by_key.setdefault(fields.key, candidate)
            if previous is not candidate:
                self.groups[fields.key].append(candidate)

    def decisions(self) -> dict[Origin, Disposition]:
        """Conclui os grupos sem usar o desempate para escolher preço divergente."""
        result = {}
        for key, later in self.groups.items():
            first = self.by_key[key]
            candidates = [first, *later]
            descriptions = [_descriptions(item.raw) for item in candidates]
            disputed = tuple(
                field
                for field in descriptions[0]
                if len({desc[field] for desc in descriptions}) > 1
            )
            if len({item.measure for item in candidates}) > 1:
                reasons = ("CONFLITO_PRECO",) + (
                    ("DIVERGENCIA_DESCRITIVA",) if disputed else ()
                )
                for item in candidates:
                    result[item.origin] = Disposition(
                        "CONFLITO_PRECO", None, False, disputed, reasons
                    )
            elif disputed:
                for item in candidates:
                    # Só a medida comum tem contribuição única. Cada atributo continua associado à sua origem.
                    result[item.origin] = Disposition(
                        "DIVERGENCIA_DESCRITIVA",
                        first.origin,
                        item is first,
                        disputed,
                        ("DIVERGENCIA_DESCRITIVA",),
                    )
            else:
                result[first.origin] = Disposition(diagnoses=("REPETICAO_NORMALIZADA",))
                for item in later:
                    result[item.origin] = Disposition(
                        "REPETICAO_NORMALIZADA",
                        first.origin,
                        False,
                        diagnoses=("REPETICAO_NORMALIZADA",),
                    )
        for origin, exact in self.exact_copies.items():
            parent = result.get(exact, Disposition())
            result[origin] = Disposition(
                "DUPLICATA_EXATA",
                exact,
                False,
                parent.disputed,
                ("DUPLICATA_EXATA", *parent.diagnoses),
            )
        return result
