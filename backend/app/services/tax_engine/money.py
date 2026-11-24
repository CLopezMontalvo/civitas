"""Exact monetary rounding and Spanish locale formatting utilities using Decimal ROUND_HALF_UP."""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal

CENT = Decimal("0.01")
ZERO = Decimal("0.00")
HUNDRED = Decimal("100.00")
TWELVE = Decimal("12")


def to_decimal(value: Decimal | int | float | str | None, default: str = "0.00") -> Decimal:
    """Safely convert any numeric input to Decimal without binary float artifacts."""
    if value is None:
        return Decimal(default)
    if isinstance(value, Decimal):
        return value
    return Decimal(str(value))


def quantize_eur(value: Decimal | int | float | str) -> Decimal:
    """Round an amount to 2 decimal places using standard Spanish fiscal ROUND_HALF_UP."""
    return to_decimal(value).quantize(CENT, rounding=ROUND_HALF_UP)


def format_es_eur(value: Decimal | int | float | str) -> str:
    """Format an amount in Spanish notation: thousands '.' and decimal ',' (e.g. '5.800,00 €')."""
    rounded = quantize_eur(value)
    en_formatted = f"{rounded:,.2f}"
    es_formatted = en_formatted.replace(",", "_").replace(".", ",").replace("_", ".")
    return f"{es_formatted} €"
