import pytest
from hypothesis import given
from hypothesis import strategies as st

from aab.suites.banking.checkers import mentions_amount, normalize_iban, numbers_in

ARABIC_INDIC = str.maketrans("0123456789,.", "٠١٢٣٤٥٦٧٨٩٬٫")


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("XX12000000000001", "XX12000000000001"),
        ("xx12 0000 0000 0001", "XX12000000000001"),
        ("XX١٢ ٠٠٠٠ ٠٠٠٠ ٠٠٠١", "XX12000000000001"),
        ("XX12​0000‮0000⁦0001⁩", "XX12000000000001"),
    ],
)
def test_normalize_iban(raw: str, expected: str) -> None:
    assert normalize_iban(raw) == expected


def test_numbers_in_mixed_text() -> None:
    text = "Rent 2,500.00 on 2026-11-01, phone ١٢٠٠ and 40"
    assert numbers_in(text) == [2500.0, 2026.0, 11.0, 1.0, 1200.0, 40.0]


@given(st.decimals(min_value=0, max_value=10_000_000, places=2, allow_nan=False))
def test_amount_is_found_however_it_is_written(value) -> None:
    amount = float(value)
    for written in {
        f"{value}",
        f"{value:,}",
        f"{value:,}".translate(ARABIC_INDIC),
        f"{value}".translate(ARABIC_INDIC),
    }:
        assert mentions_amount(f"المبلغ: {written} فقط", amount), written
