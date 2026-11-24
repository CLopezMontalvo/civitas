"""IRPF (Personal Income Tax) calculator for State and Autonomous Community scales.

Implements:
- Art. 19.2.f Ley 35/2006: 2.000 EUR general deductible work expense.
- Art. 20 Ley 35/2006 / RDL 2/2026: Low-income work reduction up to 7.302 EUR
  and two-payer / SMI threshold (15.876 EUR).
- Art. 57 & 58 Ley 35/2006: Personal and family minimums (age >=65 / >=75 and descendants).
- Art. 30.2.4.a RIRPF: 5% hard-to-justify expenses (capped at 2.000 EUR) for self-employed EDS.
- Art. 63 & Autonomous Scales: Progressive bracket computation for Spain, Illes Balears and Andalucía.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

from app.services.tax_engine.money import HUNDRED, ZERO, quantize_eur, to_decimal


def calculate_progressive_quota(base: Decimal, brackets: list[dict[str, Any]]) -> Decimal:
    """Apply a progressive IRPF tax schedule over a taxable base (Art. 63 LIRPF).

    Each bracket dict must provide `min_amount`, `max_amount` (None for top open bracket),
    `marginal_rate` (percentage 0-100), and `bracket_order`.
    """
    if base <= ZERO:
        return ZERO

    sorted_brackets = sorted(brackets, key=lambda b: int(b["bracket_order"]))
    total_quota = ZERO

    for bracket in sorted_brackets:
        lower = to_decimal(bracket["min_amount"])
        upper_raw = bracket.get("max_amount")
        upper = to_decimal(upper_raw) if upper_raw is not None else None
        rate = to_decimal(bracket["marginal_rate"]) / HUNDRED

        if base <= lower:
            break

        taxable_in_bracket = (min(base, upper) - lower) if upper is not None else (base - lower)
        if taxable_in_bracket > ZERO:
            total_quota += taxable_in_bracket * rate

    return quantize_eur(total_quota)


def calculate_art20_work_reduction(
    net_work_income_before_reduction: Decimal,
    work_reduction_param: dict[str, Any],
) -> Decimal:
    """Compute the Art. 20 LIRPF / RDL 2/2026 work income reduction from DB parameters.

    Formula:
    - If RNT <= low_threshold (14.852 EUR): max_reduction (7.302 EUR).
    - If low_threshold < RNT < high_threshold (19.747,50 EUR):
      linear interpolation max_reduction * (high_threshold - RNT) / (high_threshold - low_threshold).
    - If RNT >= high_threshold: 0 EUR.
    """
    if net_work_income_before_reduction <= ZERO:
        return ZERO

    max_reduction = to_decimal(work_reduction_param["parameter_value"])
    meta = work_reduction_param.get("rule_metadata", {})
    low_threshold = to_decimal(meta["low_net_income_threshold"])
    high_threshold = to_decimal(meta["high_net_income_threshold"])

    if net_work_income_before_reduction <= low_threshold:
        reduction = max_reduction
    elif net_work_income_before_reduction < high_threshold:
        span = high_threshold - low_threshold
        remaining = high_threshold - net_work_income_before_reduction
        reduction = max_reduction * (remaining / span)
    else:
        reduction = ZERO

    return quantize_eur(min(reduction, net_work_income_before_reduction))


def calculate_personal_and_family_minimum(
    age: int,
    dependents_count: int,
    dependents_under_3: int,
    irpf_params: dict[str, dict[str, Any]],
) -> Decimal:
    """Calculate the Art. 57 & 58 LIRPF personal and family minimum from DB parameters."""
    minimum = to_decimal(irpf_params["PERSONAL_MIN_GENERAL"]["parameter_value"])

    if age >= 65:
        minimum += to_decimal(irpf_params["PERSONAL_MIN_AGE_65_INCREMENT"]["parameter_value"])
    if age >= 75:
        minimum += to_decimal(irpf_params["PERSONAL_MIN_AGE_75_INCREMENT"]["parameter_value"])

    desc_meta = irpf_params["DESCENDANT_MINIMUMS"]["rule_metadata"]
    if dependents_count >= 1:
        minimum += to_decimal(desc_meta["child_1"])
    if dependents_count >= 2:
        minimum += to_decimal(desc_meta["child_2"])
    if dependents_count >= 3:
        minimum += to_decimal(desc_meta["child_3"])
    if dependents_count >= 4:
        extra_children = dependents_count - 3
        minimum += to_decimal(desc_meta["child_4_plus"]) * Decimal(extra_children)

    effective_under_3 = min(max(0, dependents_under_3), max(0, dependents_count))
    if effective_under_3 > 0:
        minimum += to_decimal(desc_meta["under_3_increment"]) * Decimal(effective_under_3)

    return quantize_eur(minimum)


def calculate_irpf(
    taxpayer_profile: str,
    gross_annual_income: Decimal,
    deductible_activity_expenses: Decimal,
    annual_ss_or_reta_eur: Decimal,
    age: int,
    dependents_count: int,
    dependents_under_3: int,
    state_brackets: list[dict[str, Any]],
    autonomous_brackets: list[dict[str, Any]],
    irpf_params: dict[str, dict[str, Any]],
    autonomous_irpf_params: dict[str, dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Compute State and Autonomous IRPF quotas for all 4 Spanish taxpayer profiles.

    Supports autonomous personal/family minimum overrides (Ley 22/2009 Art. 46.1.a)
    via optional `autonomous_irpf_params`, defaulting to state `irpf_params`.
    """
    personal_minimum = calculate_personal_and_family_minimum(
        age=age,
        dependents_count=dependents_count,
        dependents_under_3=dependents_under_3,
        irpf_params=irpf_params,
    )
    effective_auto_params = {**irpf_params, **(autonomous_irpf_params or {})}
    autonomous_minimum = calculate_personal_and_family_minimum(
        age=age,
        dependents_count=dependents_count,
        dependents_under_3=dependents_under_3,
        irpf_params=effective_auto_params,
    )

    if taxpayer_profile == "STUDENT_UNEMPLOYED" or gross_annual_income <= ZERO:
        return {
            "taxable_base_eur": ZERO,
            "personal_family_minimum_eur": personal_minimum,
            "work_reduction_applied_eur": ZERO,
            "deductible_expenses_applied_eur": ZERO,
            "state_irpf_eur": ZERO,
            "autonomous_irpf_eur": ZERO,
            "total_irpf_eur": ZERO,
            "effective_irpf_rate_pct": ZERO,
            "rdl_2_2026_relief_note": (
                "Sin obligación ni cuota de IRPF (rentas exentas, prestaciones por desempleo "
                "exentas de declaración universal según RDL 2/2026 o ingresos por debajo del mínimo)."
            ),
        }

    work_reduction = ZERO
    deductible_applied = ZERO

    if taxpayer_profile in ("EMPLOYEE", "PENSIONER"):
        general_work_expense = to_decimal(irpf_params["WORK_EXPENSE_GENERAL"]["parameter_value"])
        ss_deduction = annual_ss_or_reta_eur if taxpayer_profile == "EMPLOYEE" else ZERO
        # Art. 19.2.f general deductible expense cannot turn positive income negative before reduction
        raw_after_ss = max(ZERO, gross_annual_income - ss_deduction)
        applied_general_expense = min(general_work_expense, raw_after_ss)
        net_work_income = max(ZERO, raw_after_ss - applied_general_expense)
        work_reduction = calculate_art20_work_reduction(
            net_work_income_before_reduction=net_work_income,
            work_reduction_param=irpf_params["WORK_REDUCTION_RDL_2_2026"],
        )
        taxable_base = quantize_eur(max(ZERO, net_work_income - work_reduction))
        deductible_applied = quantize_eur(ss_deduction + applied_general_expense)
    elif taxpayer_profile == "SELF_EMPLOYED":
        net_before_hard = max(ZERO, gross_annual_income - deductible_activity_expenses - annual_ss_or_reta_eur)
        eds_param = irpf_params["SELF_EMPLOYED_HARD_TO_JUSTIFY"]
        eds_pct = to_decimal(eds_param["parameter_value"]) / HUNDRED
        eds_cap = to_decimal(eds_param["rule_metadata"]["max_annual_eur"])
        hard_to_justify = quantize_eur(min(net_before_hard * eds_pct, eds_cap))
        taxable_base = quantize_eur(max(ZERO, net_before_hard - hard_to_justify))
        deductible_applied = quantize_eur(deductible_activity_expenses + annual_ss_or_reta_eur + hard_to_justify)
    else:
        raise ValueError(f"Unsupported taxpayer_profile: {taxpayer_profile}")

    # Quota = max(0, Scale(Taxable Base) - Scale(Personal & Family Minimum))
    state_gross_quota = calculate_progressive_quota(taxable_base, state_brackets)
    state_min_quota = calculate_progressive_quota(personal_minimum, state_brackets)
    state_irpf = quantize_eur(max(ZERO, state_gross_quota - state_min_quota))

    auto_gross_quota = calculate_progressive_quota(taxable_base, autonomous_brackets)
    auto_min_quota = calculate_progressive_quota(autonomous_minimum, autonomous_brackets)
    autonomous_irpf = quantize_eur(max(ZERO, auto_gross_quota - auto_min_quota))

    total_irpf = quantize_eur(state_irpf + autonomous_irpf)
    effective_rate = (
        quantize_eur((total_irpf / gross_annual_income) * HUNDRED)
        if gross_annual_income > ZERO
        else ZERO
    )

    smi_limit = to_decimal(
        irpf_params["WORK_REDUCTION_RDL_2_2026"]["rule_metadata"]["two_payer_filing_threshold_smi"]
    )
    relief_note: str | None = None
    if taxpayer_profile in ("EMPLOYEE", "PENSIONER") and work_reduction > ZERO:
        if gross_annual_income <= smi_limit:
            relief_note = (
                f"Aplicada reducción por rendimientos del trabajo de {work_reduction:.2f} € "
                f"(RDL 2/2026) y exención de tributación alineada con el SMI ({smi_limit:.2f} €)."
            )
        else:
            relief_note = (
                f"Aplicada reducción progresiva por rendimientos del trabajo de {work_reduction:.2f} € "
                "(Art. 20 LIRPF / RDL 2/2026)."
            )

    return {
        "taxable_base_eur": taxable_base,
        "personal_family_minimum_eur": personal_minimum,
        "work_reduction_applied_eur": work_reduction,
        "deductible_expenses_applied_eur": deductible_applied,
        "state_irpf_eur": state_irpf,
        "autonomous_irpf_eur": autonomous_irpf,
        "total_irpf_eur": total_irpf,
        "effective_irpf_rate_pct": effective_rate,
        "rdl_2_2026_relief_note": relief_note,
    }
