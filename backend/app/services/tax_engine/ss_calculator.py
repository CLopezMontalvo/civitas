"""Social Security worker contributions (General Regime) and RETA 15-bracket calculator.

Implements:
- Orden de Cotización 2025/2026 (Contingencias Comunes 4,70%, Desempleo 1,55%/1,60%,
  Formación Profesional 0,10% y MEI 0,15%/0,13% con tope mínimo y máximo mensual).
- Real Decreto-ley 13/2022 (RETA): 7% generic expense deduction for natural persons
  and lookup across the 15 official monthly net-income brackets.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

from app.services.tax_engine.money import HUNDRED, TWELVE, ZERO, quantize_eur, to_decimal


def calculate_employee_ss(
    gross_annual_salary: Decimal,
    contract_type: str,
    ss_rate_cfg: dict[str, Any],
) -> dict[str, Any]:
    """Calculate worker-side Social Security contributions under the General Regime."""
    if gross_annual_salary <= ZERO:
        return {
            "monthly_contribution_base_eur": ZERO,
            "total_rate_pct": ZERO,
            "annual_employee_ss_eur": ZERO,
            "common_contingencies_eur": ZERO,
            "unemployment_eur": ZERO,
            "professional_training_eur": ZERO,
            "mei_eur": ZERO,
        }

    min_base = to_decimal(ss_rate_cfg["min_monthly_base_eur"])
    max_base = to_decimal(ss_rate_cfg["max_monthly_base_eur"])
    raw_monthly = gross_annual_salary / TWELVE
    clamped_monthly_base = quantize_eur(min(max(raw_monthly, min_base), max_base))
    annual_base = clamped_monthly_base * TWELVE

    cc_pct = to_decimal(ss_rate_cfg["common_contingencies_worker_pct"])
    unemp_pct = to_decimal(ss_rate_cfg["unemployment_worker_pct"])
    fp_pct = to_decimal(ss_rate_cfg["professional_training_worker_pct"])
    mei_pct = to_decimal(ss_rate_cfg["mei_worker_pct"])
    total_pct = cc_pct + unemp_pct + fp_pct + mei_pct

    cc_eur = quantize_eur(annual_base * (cc_pct / HUNDRED))
    unemp_eur = quantize_eur(annual_base * (unemp_pct / HUNDRED))
    fp_eur = quantize_eur(annual_base * (fp_pct / HUNDRED))
    mei_eur = quantize_eur(annual_base * (mei_pct / HUNDRED))
    total_eur = quantize_eur(cc_eur + unemp_eur + fp_eur + mei_eur)

    return {
        "contract_type": contract_type,
        "monthly_contribution_base_eur": clamped_monthly_base,
        "total_rate_pct": quantize_eur(total_pct),
        "annual_employee_ss_eur": total_eur,
        "common_contingencies_eur": cc_eur,
        "unemployment_eur": unemp_eur,
        "professional_training_eur": fp_eur,
        "mei_eur": mei_eur,
    }


def calculate_reta_ss(
    gross_annual_income: Decimal,
    deductible_activity_expenses: Decimal,
    reta_brackets: list[dict[str, Any]],
    generic_deduction_pct: Decimal,
) -> dict[str, Any]:
    """Calculate annual self-employed (RETA) Social Security quota across the 15 official brackets.

    Per Art. 308.1.c TRLGSS (RDL 13/2022):
    1. Net yield before RETA = max(0, gross_annual_income - deductible_activity_expenses).
    2. Computable RETA base applies the 7% generic deduction for natural persons:
       computable_annual = net_yield_before_reta * (1 - 0.07).
    3. Monthly net computable income = computable_annual / 12.
    4. Locate matching bracket in the 15-bracket table and annualize `min_monthly_quota_eur * 12`.
    """
    net_yield = max(ZERO, gross_annual_income - deductible_activity_expenses)
    deduction_factor = Decimal("1.00") - (generic_deduction_pct / HUNDRED)
    computable_annual = quantize_eur(net_yield * deduction_factor)
    monthly_net_income = quantize_eur(computable_annual / TWELVE)

    sorted_brackets = sorted(reta_brackets, key=lambda b: int(b["bracket_number"]))
    selected_bracket = sorted_brackets[0]

    for bracket in sorted_brackets:
        lower = to_decimal(bracket["min_monthly_net_income"])
        upper_raw = bracket.get("max_monthly_net_income")
        upper = to_decimal(upper_raw) if upper_raw is not None else None
        if upper is None:
            if monthly_net_income > lower:
                selected_bracket = bracket
                break
        else:
            # First bracket covers <= 670; subsequent brackets cover (lower, upper]
            if int(bracket["bracket_number"]) == 1 and monthly_net_income <= upper:
                selected_bracket = bracket
                break
            if lower < monthly_net_income <= upper:
                selected_bracket = bracket
                break

    monthly_quota = to_decimal(selected_bracket["min_monthly_quota_eur"])
    annual_quota = quantize_eur(monthly_quota * TWELVE)

    return {
        "bracket_number": int(selected_bracket["bracket_number"]),
        "table_type": selected_bracket["table_type"],
        "computable_monthly_net_income_eur": monthly_net_income,
        "selected_contribution_base_eur": to_decimal(selected_bracket["min_contribution_base"]),
        "contribution_rate_pct": to_decimal(selected_bracket["contribution_rate_pct"]),
        "monthly_quota_eur": monthly_quota,
        "annual_reta_quota_eur": annual_quota,
    }
