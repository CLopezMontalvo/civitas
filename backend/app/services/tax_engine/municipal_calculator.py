"""Municipal tax calculator for IBI Urbano and IVTM across pilot municipalities."""

from __future__ import annotations

from decimal import Decimal
from typing import Any

from app.services.tax_engine.money import HUNDRED, ZERO, quantize_eur, to_decimal


def calculate_municipal_taxes(
    cadastral_value_eur: Decimal | None,
    has_property: bool,
    vehicle_cvf_bracket: str,
    municipal_ordinances: list[dict[str, Any]],
) -> dict[str, Any]:
    """Compute urban IBI and motor vehicle tax (IVTM) from municipal ordinances.

    100% of both taxes flows directly into the Municipality budget (TRLRHL).
    """
    ibi_ordinance = next(
        (item for item in municipal_ordinances if item["tax_type"] == "IBI_URBAN"),
        None,
    )
    ivtm_ordinance = next(
        (
            item
            for item in municipal_ordinances
            if item["tax_type"] == "IVTM" and item["bracket_code"] == vehicle_cvf_bracket
        ),
        None,
    )

    ibi_eur = ZERO
    applied_cadastral_value = ZERO
    ibi_rate_pct = ZERO
    if has_property and ibi_ordinance is not None:
        ibi_rate_pct = to_decimal(ibi_ordinance["tax_rate_pct"])
        if cadastral_value_eur is None:
            applied_cadastral_value = to_decimal(ibi_ordinance["default_reference_base_eur"])
        else:
            applied_cadastral_value = max(ZERO, to_decimal(cadastral_value_eur))
        ibi_eur = quantize_eur(applied_cadastral_value * (ibi_rate_pct / HUNDRED))

    ivtm_eur = ZERO
    if ivtm_ordinance is not None and ivtm_ordinance.get("fixed_annual_quota_eur") is not None:
        ivtm_eur = quantize_eur(to_decimal(ivtm_ordinance["fixed_annual_quota_eur"]))

    total_municipal_eur = quantize_eur(ibi_eur + ivtm_eur)

    return {
        "applied_cadastral_value_eur": applied_cadastral_value,
        "ibi_rate_pct": ibi_rate_pct,
        "ibi_eur": ibi_eur,
        "vehicle_cvf_bracket": vehicle_cvf_bracket,
        "ivtm_eur": ivtm_eur,
        "total_municipal_eur": total_municipal_eur,
        "ibi_ordinance": ibi_ordinance,
        "ivtm_ordinance": ivtm_ordinance,
    }
