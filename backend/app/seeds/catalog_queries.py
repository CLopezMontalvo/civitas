"""Pure-Python read accessors over the canonical 2025/2026 fiscal catalog."""

from __future__ import annotations

from typing import Any

from app.seeds.fiscal_catalog_2025_2026 import (
    BUDGET_ALLOCATIONS,
    FISCAL_YEAR,
    HEALTH_LIFE_EPISODES,
    INDIRECT_TAXES,
    INE_CONSUMPTION_BASELINES,
    IRPF_BRACKETS,
    IRPF_PARAMETERS,
    JURISDICTIONS,
    MUNICIPAL_ORDINANCES,
    PUBLIC_SERVICE_UNIT_COSTS,
    RETA_BRACKETS,
    SOCIAL_SECURITY_RATES,
    SOURCE_REFERENCES,
    TAX_POLICY_CHANGES,
)


def build_catalog_context(municipality_code: str) -> dict[str, Any]:
    """Assemble a complete simulation & impact context from the canonical 2025/2026 catalog."""
    sources_by_code = {ref["code"]: dict(ref) for ref in SOURCE_REFERENCES}
    jurs_by_code = {
        j["code"]: {**j, "source_reference": sources_by_code[j["source_code"]]}
        for j in JURISDICTIONS
    }
    if municipality_code not in jurs_by_code:
        raise ValueError(f"Unknown municipality code: {municipality_code}")

    mun_jur = jurs_by_code[municipality_code]
    if mun_jur["level"] != "MUNICIPALITY":
        raise ValueError(f"Jurisdiction {municipality_code} is not a MUNICIPALITY")

    auto_code = mun_jur["parent_code"]
    auto_jur = jurs_by_code[auto_code]
    state_jur = jurs_by_code[auto_jur["parent_code"]]

    irpf_params = {p["parameter_key"]: dict(p) for p in IRPF_PARAMETERS}
    ss_rate_cfg = {s["contract_type"]: dict(s) for s in SOCIAL_SECURITY_RATES}
    indirect_tax_configs = {t["tax_code"]: dict(t) for t in INDIRECT_TAXES}
    mun_ordinances = [
        dict(o) for o in MUNICIPAL_ORDINANCES if o["jurisdiction_code"] == municipality_code
    ]

    budget_by_level = {
        "STATE": [dict(b) for b in BUDGET_ALLOCATIONS if b["jurisdiction_code"] == state_jur["code"]],
        "AUTONOMOUS_COMMUNITY": [
            dict(b) for b in BUDGET_ALLOCATIONS if b["jurisdiction_code"] == auto_jur["code"]
        ],
        "MUNICIPALITY": [
            dict(b) for b in BUDGET_ALLOCATIONS if b["jurisdiction_code"] == mun_jur["code"]
        ],
    }

    return {
        "fiscal_year": FISCAL_YEAR,
        "source_references_by_code": sources_by_code,
        "state_jurisdiction": state_jur,
        "autonomous_jurisdiction": auto_jur,
        "municipality_jurisdiction": mun_jur,
        "state_irpf_brackets": [dict(b) for b in IRPF_BRACKETS[state_jur["code"]]],
        "autonomous_irpf_brackets": [dict(b) for b in IRPF_BRACKETS[auto_jur["code"]]],
        "irpf_params": irpf_params,
        "ss_rate_cfg": ss_rate_cfg,
        "reta_brackets": [dict(r) for r in RETA_BRACKETS],
        "indirect_tax_configs": indirect_tax_configs,
        "municipal_ordinances": mun_ordinances,
        "budget_allocations_by_level": budget_by_level,
        "unit_costs": [dict(u) for u in PUBLIC_SERVICE_UNIT_COSTS],
    }


def get_catalog_jurisdiction_tree() -> dict[str, Any]:
    """Build the State -> CCAA -> Municipality hierarchy tree from the canonical catalog."""
    sources_by_code = {ref["code"]: dict(ref) for ref in SOURCE_REFERENCES}
    nodes: dict[str, dict[str, Any]] = {}
    for jur in JURISDICTIONS:
        nodes[jur["code"]] = {
            "code": jur["code"],
            "ine_code": jur["ine_code"],
            "name": jur["name"],
            "level": jur["level"],
            "governing_body": jur["governing_body"],
            "fiscal_year": jur["fiscal_year"],
            "population": jur["population"],
            "source_reference": sources_by_code[jur["source_code"]],
            "children": [],
        }
    root: dict[str, Any] | None = None
    for jur in JURISDICTIONS:
        node = nodes[jur["code"]]
        if jur["parent_code"] is None:
            root = node
        else:
            nodes[jur["parent_code"]]["children"].append(node)
    if root is None:
        raise RuntimeError("Root jurisdiction ES missing in catalog")
    return root


def get_catalog_defaults(municipality_code: str, taxpayer_profile: str) -> dict[str, Any]:
    """Retrieve INE EPF consumption baseline and municipal IBI/IVTM defaults from catalog."""
    sources_by_code = {ref["code"]: dict(ref) for ref in SOURCE_REFERENCES}
    jurs_by_code = {j["code"]: j for j in JURISDICTIONS}
    mun = jurs_by_code.get(municipality_code)
    if mun is None or mun["level"] != "MUNICIPALITY":
        raise ValueError(f"Unknown municipality: {municipality_code}")
    auto_code = mun["parent_code"]

    baseline = next(
        (
            b
            for b in INE_CONSUMPTION_BASELINES
            if b["jurisdiction_code"] == auto_code and b["taxpayer_profile"] == taxpayer_profile
        ),
        None,
    )
    if baseline is None:
        raise ValueError(f"Missing INE baseline for {auto_code} / {taxpayer_profile}")

    ordinances = [o for o in MUNICIPAL_ORDINANCES if o["jurisdiction_code"] == municipality_code]
    ibi_ord = next(o for o in ordinances if o["tax_type"] == "IBI_URBAN")
    ivtm_brackets = [
        {
            "bracket_code": o["bracket_code"],
            "display_label": o["display_label"],
            "fixed_annual_quota_eur": o["fixed_annual_quota_eur"],
        }
        for o in ordinances
        if o["tax_type"] == "IVTM"
    ]

    return {
        "municipality_code": municipality_code,
        "autonomous_community_code": auto_code,
        "taxpayer_profile": taxpayer_profile,
        "fiscal_year": FISCAL_YEAR,
        "consumption_defaults": {
            "annual_spend_vat_general_eur": baseline["annual_spend_vat_general_eur"],
            "annual_spend_vat_reduced_eur": baseline["annual_spend_vat_reduced_eur"],
            "annual_spend_vat_super_reduced_eur": baseline["annual_spend_vat_super_reduced_eur"],
            "annual_fuel_liters": baseline["annual_fuel_liters"],
            "fuel_type": "GASOLINE",
            "annual_electricity_bill_eur": baseline["annual_electricity_bill_eur"],
            "annual_alcohol_tobacco_spend_eur": baseline["annual_alcohol_tobacco_spend_eur"],
            "governing_body": baseline["governing_body"],
            "source_reference": sources_by_code[baseline["source_code"]],
        },
        "municipal_defaults": {
            "default_cadastral_value_eur": ibi_ord["default_reference_base_eur"],
            "ibi_rate_pct": ibi_ord["tax_rate_pct"],
            "default_vehicle_cvf_bracket": "CVF_8_11_99",
            "ivtm_options": ivtm_brackets,
            "governing_body": mun["governing_body"],
            "source_reference": sources_by_code[ibi_ord["source_code"]],
        },
    }


def get_catalog_policy_changes() -> list[dict[str, Any]]:
    """Return all empirical tax policy changes (2025/2026) with SourceReference."""
    sources_by_code = {ref["code"]: dict(ref) for ref in SOURCE_REFERENCES}
    return [
        {
            "code": ch["code"],
            "title": ch["title"],
            "affected_tax": ch["affected_tax"],
            "legal_instrument": ch["legal_instrument"],
            "change_description": ch["change_description"],
            "empirical_justification": ch["empirical_justification"],
            "impact_category": ch["impact_category"],
            "governing_body": ch["governing_body"],
            "fiscal_year": FISCAL_YEAR,
            "source_reference": sources_by_code[ch["source_code"]],
        }
        for ch in TAX_POLICY_CHANGES
    ]


def get_catalog_budget_overview(jurisdiction_code: str) -> dict[str, Any]:
    """Return COFOG allocations and unit costs for a jurisdiction from the catalog."""
    sources_by_code = {ref["code"]: dict(ref) for ref in SOURCE_REFERENCES}
    jurs_by_code = {j["code"]: j for j in JURISDICTIONS}
    jur = jurs_by_code.get(jurisdiction_code)
    if jur is None:
        raise ValueError(f"Unknown jurisdiction code: {jurisdiction_code}")

    allocations = [
        {
            "cofog_code": a["cofog_code"],
            "category_name": a["category_name"],
            "share_pct": a["share_pct"],
            "description": a["description"],
            "governing_body": a["governing_body"],
            "fiscal_year": FISCAL_YEAR,
            "source_reference": sources_by_code[a["source_code"]],
        }
        for a in BUDGET_ALLOCATIONS
        if a["jurisdiction_code"] == jurisdiction_code
    ]

    unit_costs = [
        {
            "service_code": u["service_code"],
            "service_name": u["service_name"],
            "administrative_level": u["administrative_level"],
            "cofog_code": u["cofog_code"],
            "unit_name_singular": u["unit_name_singular"],
            "unit_name_plural": u["unit_name_plural"],
            "public_unit_cost_eur": u["public_unit_cost_eur"],
            "private_market_unit_cost_eur": u["private_market_unit_cost_eur"],
            "private_market_explanation": u["private_market_explanation"],
            "civic_badge_code": u["civic_badge_code"],
            "civic_badge_title": u["civic_badge_title"],
            "governing_body": u["governing_body"],
            "fiscal_year": FISCAL_YEAR,
            "source_reference": sources_by_code[u["source_code"]],
        }
        for u in PUBLIC_SERVICE_UNIT_COSTS
        if u["jurisdiction_code"] == jurisdiction_code or u["jurisdiction_code"] == "ES"
    ]

    return {
        "jurisdiction": {
            "code": jur["code"],
            "ine_code": jur["ine_code"],
            "name": jur["name"],
            "level": jur["level"],
            "governing_body": jur["governing_body"],
            "fiscal_year": jur["fiscal_year"],
            "population": jur["population"],
            "source_reference": sources_by_code[jur["source_code"]],
        },
        "allocations": allocations,
        "unit_costs": unit_costs,
    }


def get_catalog_health_life_episodes() -> list[dict[str, Any]]:
    """Return canonical health life episodes with resolved official source references."""
    sources_by_code = {ref["code"]: dict(ref) for ref in SOURCE_REFERENCES}
    episodes: list[dict[str, Any]] = []
    for ep in HEALTH_LIFE_EPISODES:
        ep_dict = dict(ep)
        src_code = ep_dict["source_code"]
        ep_dict["source_reference"] = sources_by_code.get(src_code, {
            "code": src_code,
            "title": "Ministerio de Sanidad — RAE-CMBD",
            "legal_citation": "Sistema de Información de Atención Especializada",
            "official_url": "https://www.sanidad.gob.es/",
            "publisher": "Ministerio de Sanidad",
            "fiscal_year": FISCAL_YEAR,
        })
        ep_dict["fiscal_year"] = FISCAL_YEAR
        episodes.append(ep_dict)
    return episodes
