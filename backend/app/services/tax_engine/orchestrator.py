"""Tax engine orchestrator combining direct, social security, indirect and local taxes."""

from __future__ import annotations

from decimal import Decimal
from typing import Any

from app.services.tax_engine.indirect_tax_calculator import calculate_indirect_taxes
from app.services.tax_engine.irpf_calculator import calculate_irpf
from app.services.tax_engine.money import HUNDRED, ZERO, quantize_eur, to_decimal
from app.services.tax_engine.municipal_calculator import calculate_municipal_taxes
from app.services.tax_engine.ss_calculator import calculate_employee_ss, calculate_reta_ss


def run_full_tax_simulation(
    payload: dict[str, Any],
    context: dict[str, Any],
) -> dict[str, Any]:
    """Execute the full Spanish multi-level tax calculation using repository context.

    `context` provides all normative datasets loaded from PostgreSQL (or catalog):
    - `state_jurisdiction`, `autonomous_jurisdiction`, `municipality_jurisdiction`
    - `state_irpf_brackets`, `autonomous_irpf_brackets`, `irpf_params`
    - `ss_rate_cfg`, `reta_brackets`, `indirect_tax_configs`, `municipal_ordinances`
    - `source_references_by_code`
    """
    profile = str(payload["taxpayer_profile"])
    gross_income = max(ZERO, to_decimal(payload.get("gross_annual_income_eur", "0.00")))
    deductible_expenses = max(ZERO, to_decimal(payload.get("deductible_activity_expenses_eur", "0.00")))
    contract_type = str(payload.get("contract_type", "INDEFINITE"))
    age = int(payload.get("age", 35))
    dependents_count = int(payload.get("dependents_count", 0))
    dependents_under_3 = int(payload.get("dependents_under_3", 0))

    sources = context["source_references_by_code"]
    state_jur = context["state_jurisdiction"]
    auto_jur = context["autonomous_jurisdiction"]
    mun_jur = context["municipality_jurisdiction"]

    # 1. Social Security / RETA
    employee_ss_eur = ZERO
    reta_ss_eur = ZERO
    ss_detail: dict[str, Any] = {}

    if profile == "EMPLOYEE" and gross_income > ZERO:
        ss_detail = calculate_employee_ss(
            gross_annual_salary=gross_income,
            contract_type=contract_type,
            ss_rate_cfg=context["ss_rate_cfg"][contract_type],
        )
        employee_ss_eur = ss_detail["annual_employee_ss_eur"]
    elif profile == "SELF_EMPLOYED" and gross_income > ZERO:
        generic_pct = to_decimal(
            context["irpf_params"]["RETA_GENERIC_EXPENSE_DEDUCTION_PCT"]["parameter_value"]
        )
        ss_detail = calculate_reta_ss(
            gross_annual_income=gross_income,
            deductible_activity_expenses=deductible_expenses,
            reta_brackets=context["reta_brackets"],
            generic_deduction_pct=generic_pct,
        )
        reta_ss_eur = ss_detail["annual_reta_quota_eur"]

    total_social_security_eur = quantize_eur(employee_ss_eur + reta_ss_eur)

    # 2. IRPF (State + Autonomous Community)
    irpf_result = calculate_irpf(
        taxpayer_profile=profile,
        gross_annual_income=gross_income,
        deductible_activity_expenses=deductible_expenses,
        annual_ss_or_reta_eur=total_social_security_eur,
        age=age,
        dependents_count=dependents_count,
        dependents_under_3=dependents_under_3,
        state_brackets=context["state_irpf_brackets"],
        autonomous_brackets=context["autonomous_irpf_brackets"],
        irpf_params=context["irpf_params"],
    )

    # 3. Indirect Taxes (VAT + Excise Duties with Ley 22/2009 cession)
    indirect_result = calculate_indirect_taxes(
        consumption=payload.get("consumption", {}),
        indirect_tax_configs=context["indirect_tax_configs"],
    )

    # 4. Municipal Taxes (IBI + IVTM)
    cadastral_raw = payload.get("cadastral_value_eur")
    cadastral_val = to_decimal(cadastral_raw) if cadastral_raw is not None else None
    municipal_result = calculate_municipal_taxes(
        cadastral_value_eur=cadastral_val,
        has_property=bool(payload.get("has_property", True)),
        vehicle_cvf_bracket=str(payload.get("vehicle_cvf_bracket", "CVF_8_11_99")),
        municipal_ordinances=context["municipal_ordinances"],
    )

    # 5. Multi-tier attribution (State vs Autonomous Community vs Municipality)
    state_total_eur = quantize_eur(
        irpf_result["state_irpf_eur"]
        + total_social_security_eur
        + indirect_result["state_indirect_eur"]
    )
    autonomous_total_eur = quantize_eur(
        irpf_result["autonomous_irpf_eur"] + indirect_result["autonomous_indirect_eur"]
    )
    municipal_total_eur = municipal_result["total_municipal_eur"]
    grand_total_eur = quantize_eur(state_total_eur + autonomous_total_eur + municipal_total_eur)

    # Effective overall tax burden (over gross income + indirect consumption base if 0 income)
    if gross_income > ZERO:
        effective_rate_pct = quantize_eur((grand_total_eur / gross_income) * HUNDRED)
    else:
        consumption_total = (
            to_decimal(payload.get("consumption", {}).get("annual_spend_vat_general_eur", 0))
            + to_decimal(payload.get("consumption", {}).get("annual_spend_vat_reduced_eur", 0))
            + to_decimal(payload.get("consumption", {}).get("annual_spend_vat_super_reduced_eur", 0))
            + to_decimal(payload.get("consumption", {}).get("annual_electricity_bill_eur", 0))
            + to_decimal(payload.get("consumption", {}).get("annual_alcohol_tobacco_spend_eur", 0))
        )
        effective_rate_pct = (
            quantize_eur((grand_total_eur / consumption_total) * HUNDRED)
            if consumption_total > ZERO
            else ZERO
        )

    # 6. Itemized breakdown cards with SourcePopover metadata
    line_items = [
        {
            "code": "IRPF_STATE",
            "label": "IRPF — Tramo Estatal",
            "amount_eur": irpf_result["state_irpf_eur"],
            "administrative_level": "STATE",
            "governing_body": state_jur["governing_body"],
            "fiscal_year": state_jur["fiscal_year"],
            "source_reference": sources["BOE-LIRPF-CONSOLIDADA-2026"],
        },
        {
            "code": "IRPF_AUTONOMOUS",
            "label": f"IRPF — Tramo Autonómico ({auto_jur['name']})",
            "amount_eur": irpf_result["autonomous_irpf_eur"],
            "administrative_level": "AUTONOMOUS_COMMUNITY",
            "governing_body": auto_jur["governing_body"],
            "fiscal_year": auto_jur["fiscal_year"],
            "source_reference": sources[auto_jur["source_code"]],
        },
        {
            "code": "SOCIAL_SECURITY",
            "label": (
                f"Cotización RETA (Tramo {ss_detail.get('bracket_number', '-')})"
                if profile == "SELF_EMPLOYED"
                else "Cotizaciones a la Seguridad Social (Trabajador)"
            ),
            "amount_eur": total_social_security_eur,
            "administrative_level": "STATE",
            "governing_body": "Gobierno de España — Tesorería General de la Seguridad Social (TGSS)",
            "fiscal_year": state_jur["fiscal_year"],
            "source_reference": (
                sources["BOE-RDL-13-2022-RETA"]
                if profile == "SELF_EMPLOYED"
                else sources["BOE-TGSS-COTIZACION-2026"]
            ),
        },
        {
            "code": "VAT_TOTAL",
            "label": "IVA Soportado (21% / 10% / 4% — Cesión 50% Estado / 50% CCAA)",
            "amount_eur": indirect_result["total_vat_eur"],
            "administrative_level": "STATE",
            "governing_body": "Gobierno de España / Cesión 50% CCAA (Ley 22/2009)",
            "fiscal_year": state_jur["fiscal_year"],
            "source_reference": sources["BOE-IVA-IIEE-LEY22-2009"],
        },
        {
            "code": "EXCISE_DUTIES",
            "label": "Impuestos Especiales (Hidrocarburos, Electricidad, Alcohol y Tabaco)",
            "amount_eur": indirect_result["total_excise_eur"],
            "administrative_level": "AUTONOMOUS_COMMUNITY",
            "governing_body": "Gobierno de España / Cesión Autonómica IIEE (Ley 22/2009)",
            "fiscal_year": state_jur["fiscal_year"],
            "source_reference": sources["BOE-IVA-IIEE-LEY22-2009"],
        },
        {
            "code": "MUNICIPAL_IBI",
            "label": f"IBI Urbano ({mun_jur['name']} — {municipal_result['ibi_rate_pct']}%)",
            "amount_eur": municipal_result["ibi_eur"],
            "administrative_level": "MUNICIPALITY",
            "governing_body": mun_jur["governing_body"],
            "fiscal_year": mun_jur["fiscal_year"],
            "source_reference": sources[mun_jur["source_code"]],
        },
        {
            "code": "MUNICIPAL_IVTM",
            "label": f"IVTM — Impuesto de Vehículos ({mun_jur['name']})",
            "amount_eur": municipal_result["ivtm_eur"],
            "administrative_level": "MUNICIPALITY",
            "governing_body": mun_jur["governing_body"],
            "fiscal_year": mun_jur["fiscal_year"],
            "source_reference": sources[mun_jur["source_code"]],
        },
    ]

    return {
        "fiscal_year": state_jur["fiscal_year"],
        "taxpayer_profile": profile,
        "state_jurisdiction": state_jur,
        "autonomous_jurisdiction": auto_jur,
        "municipality_jurisdiction": mun_jur,
        "irpf": irpf_result,
        "social_security": ss_detail,
        "total_social_security_eur": total_social_security_eur,
        "indirect_taxes": indirect_result,
        "municipal_taxes": {
            "applied_cadastral_value_eur": municipal_result["applied_cadastral_value_eur"],
            "ibi_rate_pct": municipal_result["ibi_rate_pct"],
            "ibi_eur": municipal_result["ibi_eur"],
            "vehicle_cvf_bracket": municipal_result["vehicle_cvf_bracket"],
            "ivtm_eur": municipal_result["ivtm_eur"],
            "total_municipal_eur": municipal_total_eur,
        },
        "tier_distribution": {
            "state_eur": state_total_eur,
            "autonomous_eur": autonomous_total_eur,
            "municipal_eur": municipal_total_eur,
            "total_taxes_eur": grand_total_eur,
            "effective_total_rate_pct": effective_rate_pct,
        },
        "line_items": line_items,
    }
