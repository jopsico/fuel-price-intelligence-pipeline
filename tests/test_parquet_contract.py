from datetime import date
from decimal import ROUND_HALF_UP, Decimal, localcontext

import pyarrow as pa
import pyarrow.parquet as pq
import pytest


def test_money_contract_round_trip(tmp_path):
    with localcontext(prec=34, rounding=ROUND_HALF_UP):
        factor = Decimal("1.076001908816778381155536554292679")
        nominal = Decimal("6.1230")
        persisted_factor = factor.quantize(Decimal("0.000000000000001"))
        real = (nominal * factor).quantize(Decimal("0.00000001"))
        assert persisted_factor == Decimal("1.076001908816778")
        assert real == Decimal("6.58835969")
        assert Decimal("1.2345").quantize(Decimal("0.001")) == Decimal("1.235")
        assert Decimal("-1.2345").quantize(Decimal("0.001")) == Decimal("-1.235")

    schema = pa.schema(
        [
            ("cnpj", pa.string()),
            ("cep", pa.string()),
            ("dia", pa.date32()),
            ("venda", pa.decimal128(34, 4)),
            ("taxa", pa.decimal128(34, 2)),
            ("fator", pa.decimal128(34, 15)),
            ("venda_real", pa.decimal128(34, 8)),
        ]
    )
    row = {
        "cnpj": "00000000000001",
        "cep": "01234567",
        "dia": date(2025, 1, 1),
        "venda": nominal,
        "taxa": Decimal("-0.11"),
        "fator": persisted_factor,
        "venda_real": real,
    }
    path = tmp_path / "contract.parquet"
    pq.write_table(pa.Table.from_pylist([row, dict.fromkeys(row)], schema=schema), path)
    restored = pq.read_table(path)
    assert restored.schema == schema
    assert restored.to_pylist() == [row, dict.fromkeys(row)]
    for name, scale in (("venda", 4), ("taxa", 2), ("fator", 15), ("venda_real", 8)):
        value = restored[name][0].as_py()
        assert isinstance(value, Decimal)
        assert value.as_tuple().exponent == -scale


def test_decimal_refuses_lossy_cast():
    with pytest.raises(pa.ArrowInvalid):
        pa.array([Decimal("1.001")], type=pa.decimal128(34, 2))
