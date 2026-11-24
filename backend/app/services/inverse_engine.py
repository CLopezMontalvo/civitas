"""Inverse Simulator engine: 'What if public services did not exist?'

Compares the taxpayer's actual public tax contribution against the equivalent
private-market cost of healthcare, education, municipal urban services and
transport/infrastructure used or guaranteed for the household.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

from app.services.tax_engine.money import ZERO, format_es_eur, quantize_eur, to_decimal


def calculate_inverse_comparison(
    total_taxes_paid_eur: Decimal,
    municipality_code: str,
    family_usage: dict[str, Any],
    context: dict[str, Any],
) -> dict[str, Any]:
    """Compare a household's annual tax contribution against private market equivalents."""
    sources = context["source_references_by_code"]
    unit_costs_by_code = {svc["service_code"]: svc for svc in context["unit_costs"]}

    mun_service_map = {
        "ES-IB-PALMA": "MUN_BASIC_SERVICES_PALMA",
        "ES-IB-INCA": "MUN_BASIC_SERVICES_INCA",
        "ES-AN-GRANADA": "MUN_BASIC_SERVICES_GRANADA",
        "ES-AN-ATARFE": "MUN_BASIC_SERVICES_ATARFE",
    }
    mun_svc_code = mun_service_map.get(municipality_code, "MUN_BASIC_SERVICES_PALMA")

    usage_spec = [
        ("SNS_PRIMARY_CARE", int(family_usage.get("primary_care_visits_per_year", 4))),
        ("SNS_ER_VISIT", int(family_usage.get("er_visits_per_year", 1))),
        ("SNS_HOSPITAL_DAY", int(family_usage.get("hospital_days_per_year", 0))),
        ("EDUC_PUBLIC_SCHOOL_YEAR", int(family_usage.get("school_children_count", 1))),
        (mun_svc_code, int(family_usage.get("household_members_municipal_services", 2))),
        (
            "STATE_INFRASTRUCTURE_MOBILITY",
            1 if family_usage.get("uses_public_transport_and_roads", True) else 0,
        ),
    ]

    line_items: list[dict[str, Any]] = []
    private_total = ZERO
    public_cost_total = ZERO

    for svc_code, quantity in usage_spec:
        if quantity <= 0 or svc_code not in unit_costs_by_code:
            continue
        svc = unit_costs_by_code[svc_code]
        qty_dec = Decimal(quantity)
        private_unit = to_decimal(svc["private_market_unit_cost_eur"])
        public_unit = to_decimal(svc["public_unit_cost_eur"])

        private_sub = quantize_eur(private_unit * qty_dec)
        public_sub = quantize_eur(public_unit * qty_dec)

        private_total = quantize_eur(private_total + private_sub)
        public_cost_total = quantize_eur(public_cost_total + public_sub)

        line_items.append(
            {
                "service_code": svc_code,
                "service_name": svc["service_name"],
                "quantity": quantity,
                "unit_label": svc["unit_name_singular"] if quantity == 1 else svc["unit_name_plural"],
                "private_unit_cost_eur": private_unit,
                "private_total_eur": private_sub,
                "public_unit_cost_eur": public_unit,
                "public_equivalent_eur": public_sub,
                "explanation": svc["private_market_explanation"],
                "governing_body": svc["governing_body"],
                "fiscal_year": context["municipality_jurisdiction"]["fiscal_year"],
                "source_reference": sources[svc["source_code"]],
            }
        )

    taxes_paid = quantize_eur(max(ZERO, to_decimal(total_taxes_paid_eur)))
    net_savings = quantize_eur(private_total - taxes_paid)
    ratio = float(round(private_total / taxes_paid, 2)) if taxes_paid > ZERO else None

    if net_savings >= ZERO:
        verdict = (
            f"Con tu aportación fiscal de {format_es_eur(taxes_paid)}/año recibes acceso a servicios públicos "
            f"valorados en {format_es_eur(private_total)}/año en el mercado privado (ahorro social neto de "
            f"{format_es_eur(net_savings)})."
        )
    else:
        verdict = (
            f"Tu aportación fiscal ({format_es_eur(taxes_paid)}/año) supera el coste de mercado privado de tu "
            f"uso directo actual ({format_es_eur(private_total)}/año), actuando como contribuyente neto solidario "
            "que financia la cobertura universal para etapas futuras (jubilación, enfermedad o educación)."
        )

    return {
        "total_taxes_paid_eur": taxes_paid,
        "private_market_total_eur": private_total,
        "public_cost_equivalent_eur": public_cost_total,
        "net_household_balance_eur": net_savings,
        "private_to_tax_ratio": ratio,
        "verdict_summary": verdict,
        "line_items": line_items,
    }
