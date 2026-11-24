"""Tangible Impact & Civic Gamification engine (COFOG mapping, unit costs and badges)."""

from __future__ import annotations

from decimal import Decimal
from typing import Any

from app.services.tax_engine.money import HUNDRED, ZERO, quantize_eur, to_decimal


def build_tangible_impact(
    tax_result: dict[str, Any],
    context: dict[str, Any],
) -> dict[str, Any]:
    """Translate tax euros across State, Autonomous and Municipal tiers into COFOG budgets,
    tangible public service units, and unlockable Civic Badges.
    """
    tiers = tax_result["tier_distribution"]
    state_eur = to_decimal(tiers["state_eur"])
    auto_eur = to_decimal(tiers["autonomous_eur"])
    mun_eur = to_decimal(tiers["municipal_eur"])
    total_taxes_eur = to_decimal(tiers["total_taxes_eur"])

    sources = context["source_references_by_code"]
    state_allocs = context["budget_allocations_by_level"]["STATE"]
    auto_allocs = context["budget_allocations_by_level"]["AUTONOMOUS_COMMUNITY"]
    mun_allocs = context["budget_allocations_by_level"]["MUNICIPALITY"]

    def _expand_tier(
        tier_amount: Decimal,
        allocations: list[dict[str, Any]],
        level: str,
        jurisdiction_name: str,
    ) -> list[dict[str, Any]]:
        rows: list[dict[str, Any]] = []
        for alloc in allocations:
            share = to_decimal(alloc["share_pct"])
            euros = quantize_eur(tier_amount * (share / HUNDRED))
            rows.append(
                {
                    "administrative_level": level,
                    "jurisdiction_name": jurisdiction_name,
                    "cofog_code": alloc["cofog_code"],
                    "category_name": alloc["category_name"],
                    "share_pct": share,
                    "allocated_eur": euros,
                    "description": alloc["description"],
                    "governing_body": alloc["governing_body"],
                    "fiscal_year": tax_result["fiscal_year"],
                    "source_reference": sources[alloc["source_code"]],
                }
            )
        return rows

    state_cofog = _expand_tier(
        state_eur, state_allocs, "STATE", tax_result["state_jurisdiction"]["name"]
    )
    auto_cofog = _expand_tier(
        auto_eur, auto_allocs, "AUTONOMOUS_COMMUNITY", tax_result["autonomous_jurisdiction"]["name"]
    )
    mun_cofog = _expand_tier(
        mun_eur, mun_allocs, "MUNICIPALITY", tax_result["municipality_jurisdiction"]["name"]
    )

    # Aggregate euro pools by COFOG code across levels
    pool_by_cofog: dict[str, Decimal] = {}
    for row in state_cofog + auto_cofog + mun_cofog:
        code = row["cofog_code"]
        pool_by_cofog[code] = quantize_eur(pool_by_cofog.get(code, ZERO) + row["allocated_eur"])

    # Convert euro pools into tangible public service units
    unit_costs: list[dict[str, Any]] = context["unit_costs"]
    mun_code = tax_result["municipality_jurisdiction"]["code"]
    tangible_units: list[dict[str, Any]] = []

    for svc in unit_costs:
        # Include state/general services plus the unit cost matching the selected municipality
        if svc["administrative_level"] == "MUNICIPALITY" and svc["jurisdiction_code"] != mun_code:
            continue

        if svc["administrative_level"] == "MUNICIPALITY":
            pool_eur = mun_eur
        elif svc["service_code"] == "STATE_SOCIAL_SHIELD_MONTH":
            pool_eur = next(
                (r["allocated_eur"] for r in state_cofog if r["cofog_code"] == "10"), ZERO
            )
        else:
            pool_eur = pool_by_cofog.get(svc["cofog_code"], ZERO)

        unit_cost = to_decimal(svc["public_unit_cost_eur"])
        units_financed = (
            float(round(pool_eur / unit_cost, 2)) if unit_cost > ZERO and pool_eur > ZERO else 0.0
        )

        extra_months = (
            round(units_financed * 12.0, 1)
            if svc["service_code"] == "EDUC_PUBLIC_SCHOOL_YEAR"
            else (
                round(units_financed * 12.0, 1)
                if svc["administrative_level"] == "MUNICIPALITY"
                else None
            )
        )

        tangible_units.append(
            {
                "service_code": svc["service_code"],
                "service_name": svc["service_name"],
                "administrative_level": svc["administrative_level"],
                "cofog_code": svc["cofog_code"],
                "allocated_pool_eur": pool_eur,
                "public_unit_cost_eur": unit_cost,
                "units_financed": units_financed,
                "equivalent_months": extra_months,
                "unit_label": (
                    svc["unit_name_singular"]
                    if abs(units_financed - 1.0) < 0.05
                    else svc["unit_name_plural"]
                ),
                "civic_badge_code": svc["civic_badge_code"],
                "governing_body": svc["governing_body"],
                "fiscal_year": tax_result["fiscal_year"],
                "source_reference": sources[svc["source_code"]],
            }
        )

    # Civic Badge evaluation
    health_pool = pool_by_cofog.get("07", ZERO)
    education_pool = pool_by_cofog.get("09", ZERO)
    infra_pool = pool_by_cofog.get("04", ZERO)
    social_pool = pool_by_cofog.get("10", ZERO)
    municipal_pool = mun_eur

    area_pools = {
        "PILAR_SANITARIO": health_pool,
        "IMPULSOR_EDUCATIVO": education_pool,
        "SOSTEN_MUNICIPAL": municipal_pool,
        "MOTOR_INFRAESTRUCTURAS": infra_pool,
        "ESCUDO_SOCIAL": social_pool,
    }
    top_area_code = max(area_pools, key=lambda k: area_pools[k]) if total_taxes_eur > ZERO else None

    badge_definitions = [
        {
            "code": "CONTRIBUYENTE_CONSCIENTE",
            "title": "Contribuyente Consciente",
            "description": "Aportación verificada al sostenimiento de los servicios públicos (directa o mediante impuestos indirectos).",
            "threshold_eur": Decimal("1.00"),
            "allocated_eur": total_taxes_eur,
            "icon": "shield-check",
        },
        {
            "code": "PILAR_SANITARIO",
            "title": "Pilar Sanitario",
            "description": "Financias al menos 2 consultas completas de Atención Primaria en el Sistema Nacional de Salud.",
            "threshold_eur": Decimal("110.00"),
            "allocated_eur": health_pool,
            "icon": "heart-pulse",
        },
        {
            "code": "IMPULSOR_EDUCATIVO",
            "title": "Impulsor Educativo",
            "description": "Contribuyes de forma significativa a la financiación de plazas escolares públicas (EDUCAbase).",
            "threshold_eur": Decimal("150.00"),
            "allocated_eur": education_pool,
            "icon": "academic-cap",
        },
        {
            "code": "SOSTEN_MUNICIPAL",
            "title": "Sostén Municipal",
            "description": f"Sostienes la limpieza viaria, parques, alumbrado y Policía Local de {tax_result['municipality_jurisdiction']['name']}.",
            "threshold_eur": Decimal("50.00"),
            "allocated_eur": municipal_pool,
            "icon": "building-office",
        },
        {
            "code": "MOTOR_INFRAESTRUCTURAS",
            "title": "Motor de Infraestructuras",
            "description": "Impulsas la red de transporte público, carreteras y transición energética.",
            "threshold_eur": Decimal("100.00"),
            "allocated_eur": infra_pool,
            "icon": "truck",
        },
        {
            "code": "ESCUDO_SOCIAL",
            "title": "Escudo Social",
            "description": "Sostienes el sistema público de pensiones, desempleo y protección social.",
            "threshold_eur": Decimal("500.00"),
            "allocated_eur": social_pool,
            "icon": "users",
        },
    ]

    badges: list[dict[str, Any]] = []
    for b in badge_definitions:
        threshold = b["threshold_eur"]
        allocated = b["allocated_eur"]
        unlocked = allocated >= threshold
        progress = min(100.0, float(round((allocated / threshold) * HUNDRED, 1))) if threshold > ZERO else 100.0
        badges.append(
            {
                "code": b["code"],
                "title": b["title"],
                "description": b["description"],
                "icon": b["icon"],
                "threshold_eur": threshold,
                "allocated_eur": allocated,
                "unlocked": unlocked,
                "progress_pct": progress,
                "is_top_impact": b["code"] == top_area_code and unlocked,
            }
        )

    return {
        "cofog_breakdown": {
            "state": state_cofog,
            "autonomous_community": auto_cofog,
            "municipality": mun_cofog,
        },
        "tangible_units": tangible_units,
        "civic_badges": badges,
        "unlocked_badge_codes": [b["code"] for b in badges if b["unlocked"]],
    }
