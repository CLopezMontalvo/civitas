"""Indirect tax calculator: VAT (Ley 37/1992), Excise Duties (Ley 38/1992) and Ley 22/2009 cession."""

from __future__ import annotations

from decimal import Decimal
from typing import Any

from app.services.tax_engine.money import HUNDRED, ZERO, quantize_eur, to_decimal


def _extract_embedded_vat(gross_spend: Decimal, vat_rate_pct: Decimal) -> Decimal:
    """Extract implicit VAT from retail VAT-included spend: spend - spend / (1 + rate)."""
    if gross_spend <= ZERO or vat_rate_pct <= ZERO:
        return ZERO
    divisor = Decimal("1.00") + (vat_rate_pct / HUNDRED)
    return quantize_eur(gross_spend - (gross_spend / divisor))


def calculate_indirect_taxes(
    consumption: dict[str, Any],
    indirect_tax_configs: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    """Compute VAT (21%, 10%, 4%) and Excise Duties (Hydrocarbons, Electricity, Alcohol/Tobacco).

    Applies Ley 22/2009 regional financing cession splits directly from DB/catalog configs:
    - VAT: 50% State / 50% Autonomous Community.
    - Hydrocarbons & Alcohol/Tobacco: 42% State / 58% Autonomous Community.
    - Electricity Excise Duty (5,11269632%): 0% State / 100% Autonomous Community.
    """
    spend_vat_21 = to_decimal(consumption.get("annual_spend_vat_general_eur"))
    spend_vat_10 = to_decimal(consumption.get("annual_spend_vat_reduced_eur"))
    spend_vat_4 = to_decimal(consumption.get("annual_spend_vat_super_reduced_eur"))
    fuel_liters = to_decimal(consumption.get("annual_fuel_liters"))
    fuel_type = str(consumption.get("fuel_type", "GASOLINE")).upper()
    electricity_bill = to_decimal(consumption.get("annual_electricity_bill_eur"))
    alcohol_tobacco_spend = to_decimal(consumption.get("annual_alcohol_tobacco_spend_eur"))

    vat_21_cfg = indirect_tax_configs["VAT_21"]
    vat_10_cfg = indirect_tax_configs["VAT_10"]
    vat_4_cfg = indirect_tax_configs["VAT_4"]

    vat_21_eur = _extract_embedded_vat(spend_vat_21, to_decimal(vat_21_cfg["rate_value"]))
    vat_10_eur = _extract_embedded_vat(spend_vat_10, to_decimal(vat_10_cfg["rate_value"]))
    vat_4_eur = _extract_embedded_vat(spend_vat_4, to_decimal(vat_4_cfg["rate_value"]))
    total_vat_eur = quantize_eur(vat_21_eur + vat_10_eur + vat_4_eur)

    # Fuel excise duty
    fuel_code = "IIEE_DIESEL" if fuel_type == "DIESEL" else "IIEE_GASOLINE"
    fuel_cfg = indirect_tax_configs[fuel_code]
    hydrocarbons_eur = quantize_eur(max(ZERO, fuel_liters) * to_decimal(fuel_cfg["rate_value"]))

    # Electricity excise duty (5.11269632% over pre-VAT bill or net base)
    elec_cfg = indirect_tax_configs["IIEE_ELECTRICITY"]
    elec_base = electricity_bill / (Decimal("1.00") + (to_decimal(vat_21_cfg["rate_value"]) / HUNDRED))
    electricity_excise_eur = quantize_eur(
        max(ZERO, elec_base) * (to_decimal(elec_cfg["rate_value"]) / HUNDRED)
    )

    # Alcohol & Tobacco effective excise duty
    alc_cfg = indirect_tax_configs["IIEE_ALCOHOL_TOBACCO"]
    alcohol_tobacco_excise_eur = quantize_eur(
        max(ZERO, alcohol_tobacco_spend) * (to_decimal(alc_cfg["rate_value"]) / HUNDRED)
    )

    total_excise_eur = quantize_eur(
        hydrocarbons_eur + electricity_excise_eur + alcohol_tobacco_excise_eur
    )
    total_indirect_eur = quantize_eur(total_vat_eur + total_excise_eur)

    # Territorial split per Ley 22/2009
    vat_state_eur = quantize_eur(
        vat_21_eur * (to_decimal(vat_21_cfg["state_share_pct"]) / HUNDRED)
        + vat_10_eur * (to_decimal(vat_10_cfg["state_share_pct"]) / HUNDRED)
        + vat_4_eur * (to_decimal(vat_4_cfg["state_share_pct"]) / HUNDRED)
    )
    vat_auto_eur = quantize_eur(total_vat_eur - vat_state_eur)

    hydro_state_eur = quantize_eur(
        hydrocarbons_eur * (to_decimal(fuel_cfg["state_share_pct"]) / HUNDRED)
    )
    hydro_auto_eur = quantize_eur(hydrocarbons_eur - hydro_state_eur)

    elec_state_eur = quantize_eur(
        electricity_excise_eur * (to_decimal(elec_cfg["state_share_pct"]) / HUNDRED)
    )
    elec_auto_eur = quantize_eur(electricity_excise_eur - elec_state_eur)

    alc_state_eur = quantize_eur(
        alcohol_tobacco_excise_eur * (to_decimal(alc_cfg["state_share_pct"]) / HUNDRED)
    )
    alc_auto_eur = quantize_eur(alcohol_tobacco_excise_eur - alc_state_eur)

    state_indirect_eur = quantize_eur(vat_state_eur + hydro_state_eur + elec_state_eur + alc_state_eur)
    autonomous_indirect_eur = quantize_eur(total_indirect_eur - state_indirect_eur)

    return {
        "vat_general_21_eur": vat_21_eur,
        "vat_reduced_10_eur": vat_10_eur,
        "vat_super_reduced_4_eur": vat_4_eur,
        "total_vat_eur": total_vat_eur,
        "excise_hydrocarbons_eur": hydrocarbons_eur,
        "excise_electricity_eur": electricity_excise_eur,
        "excise_alcohol_tobacco_eur": alcohol_tobacco_excise_eur,
        "total_excise_eur": total_excise_eur,
        "total_indirect_eur": total_indirect_eur,
        "state_indirect_eur": state_indirect_eur,
        "autonomous_indirect_eur": autonomous_indirect_eur,
    }
