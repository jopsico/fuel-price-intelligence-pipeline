"""Disposição e elegibilidade independentes por finalidade."""

from dataclasses import dataclass
from typing import NamedTuple

from fpip.transform.normalize import NormalizedFields


class Origin(NamedTuple):
    """Ordem de origem usada na política DEC040."""

    snapshot: str
    ordinal: int
    member: str

    def record(self) -> dict:
        """Converte para a representação física aprovada."""
        return {
            "snapshot": self.snapshot,
            "membro": self.member,
            "ordinal": self.ordinal,
        }


@dataclass(frozen=True, slots=True)
class Disposition:
    """Destino primário e controle de contribuição sem arbitrar atributos."""

    status: str = "REPRESENTANTE"
    representative: Origin | None = None
    contributes: bool = True
    disputed: tuple[str, ...] = ()
    diagnoses: tuple[str, ...] = ()


USES = (
    "historico",
    "estabelecimento",
    "preco",
    "geografia",
    "tempo",
    "correcao",
    "bandeira",
    "pareamento",
)


def _state(reasons: tuple[str, ...], success: str = "ELEGIVEL") -> dict:
    return {"estado": "INELEGIVEL" if reasons else success, "motivos": list(reasons)}


def eligibility(fields: NormalizedFields, disposition: Disposition) -> dict:
    """Decide apenas pré-condições locais e indica os vínculos pendentes."""
    reasons = fields.issues
    identifier = tuple(x for x in reasons if x.startswith("CNPJ_"))
    date_issues = tuple(x for x in reasons if x.startswith("DATA_"))
    price = (
        tuple(x for x in reasons if x.startswith(("VENDA_", "PRODUTO_", "UNIDADE_")))
        + date_issues
    )
    if not disposition.contributes:
        price += (disposition.status,)
    # O preço nominal nacional mensal independe de CNPJ, CEP e município.
    geo = tuple(x for x in reasons if x.startswith(("UF_", "MUNICIPIO_")))
    if set(disposition.disputed) & {"municipio", "uf", "regiao"}:
        geo += ("GEOGRAFIA_DIVERGENTE",)
    brand = tuple(x for x in reasons if x == "BANDEIRA_AUSENTE")
    if "bandeira" in disposition.disputed:
        brand += ("BANDEIRA_DIVERGENTE",)
    pair = (
        () if fields.product in ("ETANOL", "GASOLINA") else ("PRODUTO_FORA_PAREAMENTO",)
    )
    return {
        "historico": _state(()),
        "estabelecimento": _state(identifier),
        "preco": _state(price),
        "geografia": _state(geo, "PENDENTE_INTEGRACAO"),
        "tempo": _state(date_issues, "PENDENTE_INTEGRACAO"),
        "correcao": _state(price, "PENDENTE_INTEGRACAO"),
        "bandeira": _state(price + brand),
        "pareamento": _state(price + identifier + pair, "PENDENTE_CONTRAPARTE"),
    }
