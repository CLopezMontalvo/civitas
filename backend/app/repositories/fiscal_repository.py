"""Async repository for jurisdictions, tax parameters, ordinances, budgets and policy changes."""

from __future__ import annotations

from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.config import get_settings
from app.models import (
    BudgetAllocation,
    IndirectTax,
    IneConsumptionBaseline,
    IrpfBracket,
    IrpfParameter,
    Jurisdiction,
    MunicipalOrdinance,
    PublicServiceUnitCost,
    RetaBracket,
    SocialSecurityRate,
    SourceReference,
    TaxPolicyChange,
)
from app.seeds.catalog_queries import (
    build_catalog_context,
    get_catalog_budget_overview,
    get_catalog_defaults,
    get_catalog_health_life_episodes,
    get_catalog_jurisdiction_tree,
    get_catalog_policy_changes,
)


def _source_to_dict(src: SourceReference) -> dict[str, Any]:
    return {
        "code": src.code,
        "title": src.title,
        "legal_citation": src.legal_citation,
        "official_url": src.official_url,
        "publisher": src.publisher,
        "fiscal_year": src.fiscal_year,
    }


def _jurisdiction_to_dict(jur: Jurisdiction) -> dict[str, Any]:
    return {
        "id": str(jur.id),
        "code": jur.code,
        "ine_code": jur.ine_code,
        "name": jur.name,
        "level": jur.level.value if hasattr(jur.level, "value") else str(jur.level),
        "governing_body": jur.governing_body,
        "fiscal_year": jur.fiscal_year,
        "population": jur.population,
        "source_code": jur.source_reference.code,
        "source_reference": _source_to_dict(jur.source_reference),
    }


class FiscalRepository:
    """Async repository querying PostgreSQL 16 with optional catalog fallback."""

    def __init__(self, session: AsyncSession | None = None) -> None:
        self.session = session
        self.settings = get_settings()

    async def get_jurisdiction_tree(self) -> dict[str, Any]:
        if self.session is not None:
            try:
                rows = (
                    await self.session.execute(
                        select(Jurisdiction).options(selectinload(Jurisdiction.source_reference))
                    )
                ).scalars().all()
                if rows:
                    nodes: dict[str, dict[str, Any]] = {}
                    by_id = {r.id: r for r in rows}
                    for r in rows:
                        nodes[r.code] = {**_jurisdiction_to_dict(r), "children": []}
                    root: dict[str, Any] | None = None
                    for r in rows:
                        node = nodes[r.code]
                        if r.parent_id is None:
                            root = node
                        else:
                            parent = by_id[r.parent_id]
                            nodes[parent.code]["children"].append(node)
                    if root is not None:
                        return root
            except Exception:
                if not self.settings.use_catalog_fallback:
                    raise
        return get_catalog_jurisdiction_tree()

    async def get_defaults(self, municipality_code: str, taxpayer_profile: str) -> dict[str, Any]:
        if self.session is not None:
            try:
                mun = (
                    await self.session.execute(
                        select(Jurisdiction)
                        .options(selectinload(Jurisdiction.source_reference))
                        .where(Jurisdiction.code == municipality_code)
                    )
                ).scalar_one_or_none()
                if mun is not None and mun.parent_id is not None:
                    auto = (
                        await self.session.execute(
                            select(Jurisdiction).where(Jurisdiction.id == mun.parent_id)
                        )
                    ).scalar_one()
                    baseline = (
                        await self.session.execute(
                            select(IneConsumptionBaseline)
                            .options(selectinload(IneConsumptionBaseline.source_reference))
                            .where(
                                IneConsumptionBaseline.jurisdiction_id == auto.id,
                                IneConsumptionBaseline.taxpayer_profile == taxpayer_profile,
                            )
                        )
                    ).scalar_one_or_none()
                    ordinances = (
                        await self.session.execute(
                            select(MunicipalOrdinance)
                            .options(selectinload(MunicipalOrdinance.source_reference))
                            .where(MunicipalOrdinance.jurisdiction_id == mun.id)
                        )
                    ).scalars().all()
                    if baseline is not None and ordinances:
                        ibi_ord = next(o for o in ordinances if o.tax_type == "IBI_URBAN")
                        ivtm_opts = [
                            {
                                "bracket_code": o.bracket_code,
                                "display_label": o.display_label,
                                "fixed_annual_quota_eur": o.fixed_annual_quota_eur,
                            }
                            for o in ordinances
                            if o.tax_type == "IVTM"
                        ]
                        return {
                            "municipality_code": mun.code,
                            "autonomous_community_code": auto.code,
                            "taxpayer_profile": taxpayer_profile,
                            "fiscal_year": mun.fiscal_year,
                            "consumption_defaults": {
                                "annual_spend_vat_general_eur": baseline.annual_spend_vat_general_eur,
                                "annual_spend_vat_reduced_eur": baseline.annual_spend_vat_reduced_eur,
                                "annual_spend_vat_super_reduced_eur": baseline.annual_spend_vat_super_reduced_eur,
                                "annual_fuel_liters": baseline.annual_fuel_liters,
                                "fuel_type": "GASOLINE",
                                "annual_electricity_bill_eur": baseline.annual_electricity_bill_eur,
                                "annual_alcohol_tobacco_spend_eur": baseline.annual_alcohol_tobacco_spend_eur,
                                "governing_body": baseline.governing_body,
                                "source_reference": _source_to_dict(baseline.source_reference),
                            },
                            "municipal_defaults": {
                                "default_cadastral_value_eur": ibi_ord.default_reference_base_eur,
                                "ibi_rate_pct": ibi_ord.tax_rate_pct,
                                "default_vehicle_cvf_bracket": "CVF_8_11_99",
                                "ivtm_options": ivtm_opts,
                                "governing_body": mun.governing_body,
                                "source_reference": _source_to_dict(ibi_ord.source_reference),
                            },
                        }
            except Exception:
                if not self.settings.use_catalog_fallback:
                    raise
        return get_catalog_defaults(municipality_code, taxpayer_profile)

    async def load_simulation_context(self, municipality_code: str) -> dict[str, Any]:
        if self.session is not None:
            try:
                mun_jur = (
                    await self.session.execute(
                        select(Jurisdiction)
                        .options(selectinload(Jurisdiction.source_reference))
                        .where(Jurisdiction.code == municipality_code)
                    )
                ).scalar_one_or_none()
                if mun_jur is not None and mun_jur.parent_id is not None:
                    auto_jur = (
                        await self.session.execute(
                            select(Jurisdiction)
                            .options(selectinload(Jurisdiction.source_reference))
                            .where(Jurisdiction.id == mun_jur.parent_id)
                        )
                    ).scalar_one()
                    state_jur = (
                        await self.session.execute(
                            select(Jurisdiction)
                            .options(selectinload(Jurisdiction.source_reference))
                            .where(Jurisdiction.id == auto_jur.parent_id)
                        )
                    ).scalar_one()

                    src_rows = (await self.session.execute(select(SourceReference))).scalars().all()
                    sources_by_code = {s.code: _source_to_dict(s) for s in src_rows}

                    state_brackets = (
                        await self.session.execute(
                            select(IrpfBracket).where(IrpfBracket.jurisdiction_id == state_jur.id)
                        )
                    ).scalars().all()
                    auto_brackets = (
                        await self.session.execute(
                            select(IrpfBracket).where(IrpfBracket.jurisdiction_id == auto_jur.id)
                        )
                    ).scalars().all()
                    param_rows = (
                        await self.session.execute(
                            select(IrpfParameter).where(IrpfParameter.jurisdiction_id == state_jur.id)
                        )
                    ).scalars().all()
                    ss_rows = (
                        await self.session.execute(
                            select(SocialSecurityRate).where(SocialSecurityRate.jurisdiction_id == state_jur.id)
                        )
                    ).scalars().all()
                    reta_rows = (
                        await self.session.execute(
                            select(RetaBracket).where(RetaBracket.jurisdiction_id == state_jur.id)
                        )
                    ).scalars().all()
                    indirect_rows = (await self.session.execute(select(IndirectTax))).scalars().all()
                    mun_ord_rows = (
                        await self.session.execute(
                            select(MunicipalOrdinance).where(MunicipalOrdinance.jurisdiction_id == mun_jur.id)
                        )
                    ).scalars().all()

                    alloc_rows = (
                        await self.session.execute(
                            select(BudgetAllocation)
                            .options(selectinload(BudgetAllocation.source_reference))
                            .where(
                                BudgetAllocation.jurisdiction_id.in_(
                                    [state_jur.id, auto_jur.id, mun_jur.id]
                                )
                            )
                        )
                    ).scalars().all()

                    unit_rows = (
                        await self.session.execute(
                            select(PublicServiceUnitCost).options(
                                selectinload(PublicServiceUnitCost.source_reference)
                            )
                        )
                    ).scalars().all()

                    if state_brackets and auto_brackets and param_rows and ss_rows and reta_rows:
                        jur_code_by_id = {
                            state_jur.id: state_jur.code,
                            auto_jur.id: auto_jur.code,
                            mun_jur.id: mun_jur.code,
                        }
                        return {
                            "fiscal_year": mun_jur.fiscal_year,
                            "source_references_by_code": sources_by_code,
                            "state_jurisdiction": _jurisdiction_to_dict(state_jur),
                            "autonomous_jurisdiction": _jurisdiction_to_dict(auto_jur),
                            "municipality_jurisdiction": _jurisdiction_to_dict(mun_jur),
                            "state_irpf_brackets": [
                                {
                                    "bracket_order": b.bracket_order,
                                    "min_amount": b.min_amount,
                                    "max_amount": b.max_amount,
                                    "marginal_rate": b.marginal_rate,
                                }
                                for b in state_brackets
                            ],
                            "autonomous_irpf_brackets": [
                                {
                                    "bracket_order": b.bracket_order,
                                    "min_amount": b.min_amount,
                                    "max_amount": b.max_amount,
                                    "marginal_rate": b.marginal_rate,
                                }
                                for b in auto_brackets
                            ],
                            "irpf_params": {
                                p.parameter_key: {
                                    "parameter_key": p.parameter_key,
                                    "parameter_value": p.parameter_value,
                                    "rule_metadata": p.rule_metadata,
                                }
                                for p in param_rows
                            },
                            "ss_rate_cfg": {
                                s.contract_type: {
                                    "contract_type": s.contract_type,
                                    "common_contingencies_worker_pct": s.common_contingencies_worker_pct,
                                    "unemployment_worker_pct": s.unemployment_worker_pct,
                                    "professional_training_worker_pct": s.professional_training_worker_pct,
                                    "mei_worker_pct": s.mei_worker_pct,
                                    "min_monthly_base_eur": s.min_monthly_base_eur,
                                    "max_monthly_base_eur": s.max_monthly_base_eur,
                                }
                                for s in ss_rows
                            },
                            "reta_brackets": [
                                {
                                    "bracket_number": r.bracket_number,
                                    "table_type": r.table_type,
                                    "min_monthly_net_income": r.min_monthly_net_income,
                                    "max_monthly_net_income": r.max_monthly_net_income,
                                    "min_contribution_base": r.min_contribution_base,
                                    "max_contribution_base": r.max_contribution_base,
                                    "contribution_rate_pct": r.contribution_rate_pct,
                                    "min_monthly_quota_eur": r.min_monthly_quota_eur,
                                }
                                for r in reta_rows
                            ],
                            "indirect_tax_configs": {
                                t.tax_code: {
                                    "tax_code": t.tax_code,
                                    "rate_value": t.rate_value,
                                    "state_share_pct": t.state_share_pct,
                                    "autonomous_share_pct": t.autonomous_share_pct,
                                }
                                for t in indirect_rows
                            },
                            "municipal_ordinances": [
                                {
                                    "tax_type": o.tax_type,
                                    "bracket_code": o.bracket_code,
                                    "display_label": o.display_label,
                                    "tax_rate_pct": o.tax_rate_pct,
                                    "fixed_annual_quota_eur": o.fixed_annual_quota_eur,
                                    "default_reference_base_eur": o.default_reference_base_eur,
                                }
                                for o in mun_ord_rows
                            ],
                            "budget_allocations_by_level": {
                                "STATE": [
                                    {
                                        "cofog_code": a.cofog_code,
                                        "category_name": a.category_name,
                                        "share_pct": a.share_pct,
                                        "description": a.description,
                                        "governing_body": a.governing_body,
                                        "source_code": a.source_reference.code,
                                    }
                                    for a in alloc_rows
                                    if a.jurisdiction_id == state_jur.id
                                ],
                                "AUTONOMOUS_COMMUNITY": [
                                    {
                                        "cofog_code": a.cofog_code,
                                        "category_name": a.category_name,
                                        "share_pct": a.share_pct,
                                        "description": a.description,
                                        "governing_body": a.governing_body,
                                        "source_code": a.source_reference.code,
                                    }
                                    for a in alloc_rows
                                    if a.jurisdiction_id == auto_jur.id
                                ],
                                "MUNICIPALITY": [
                                    {
                                        "cofog_code": a.cofog_code,
                                        "category_name": a.category_name,
                                        "share_pct": a.share_pct,
                                        "description": a.description,
                                        "governing_body": a.governing_body,
                                        "source_code": a.source_reference.code,
                                    }
                                    for a in alloc_rows
                                    if a.jurisdiction_id == mun_jur.id
                                ],
                            },
                            "unit_costs": [
                                {
                                    "jurisdiction_code": jur_code_by_id.get(u.jurisdiction_id, mun_jur.code),
                                    "service_code": u.service_code,
                                    "service_name": u.service_name,
                                    "administrative_level": u.administrative_level.value,
                                    "cofog_code": u.cofog_code,
                                    "unit_name_singular": u.unit_name_singular,
                                    "unit_name_plural": u.unit_name_plural,
                                    "public_unit_cost_eur": u.public_unit_cost_eur,
                                    "private_market_unit_cost_eur": u.private_market_unit_cost_eur,
                                    "private_market_explanation": u.private_market_explanation,
                                    "civic_badge_code": u.civic_badge_code,
                                    "civic_badge_title": u.civic_badge_title,
                                    "governing_body": u.governing_body,
                                    "source_code": u.source_reference.code,
                                }
                                for u in unit_rows
                                if u.jurisdiction_id in (state_jur.id, mun_jur.id)
                            ],
                        }
            except Exception:
                if not self.settings.use_catalog_fallback:
                    raise
        return build_catalog_context(municipality_code)

    async def get_policy_changes(self) -> list[dict[str, Any]]:
        if self.session is not None:
            try:
                rows = (
                    await self.session.execute(
                        select(TaxPolicyChange).options(selectinload(TaxPolicyChange.source_reference))
                    )
                ).scalars().all()
                if rows:
                    return [
                        {
                            "code": r.code,
                            "title": r.title,
                            "affected_tax": r.affected_tax,
                            "legal_instrument": r.legal_instrument,
                            "change_description": r.change_description,
                            "empirical_justification": r.empirical_justification,
                            "impact_category": r.impact_category,
                            "governing_body": r.governing_body,
                            "fiscal_year": r.fiscal_year,
                            "source_reference": _source_to_dict(r.source_reference),
                        }
                        for r in rows
                    ]
            except Exception:
                if not self.settings.use_catalog_fallback:
                    raise
        return get_catalog_policy_changes()

    async def get_budget_overview(self, jurisdiction_code: str) -> dict[str, Any]:
        if self.session is not None:
            try:
                jur = (
                    await self.session.execute(
                        select(Jurisdiction)
                        .options(selectinload(Jurisdiction.source_reference))
                        .where(Jurisdiction.code == jurisdiction_code)
                    )
                ).scalar_one_or_none()
                if jur is not None:
                    allocs = (
                        await self.session.execute(
                            select(BudgetAllocation)
                            .options(selectinload(BudgetAllocation.source_reference))
                            .where(BudgetAllocation.jurisdiction_id == jur.id)
                        )
                    ).scalars().all()
                    state_jur = (
                        await self.session.execute(
                            select(Jurisdiction).where(Jurisdiction.code == "ES")
                        )
                    ).scalar_one()
                    units = (
                        await self.session.execute(
                            select(PublicServiceUnitCost)
                            .options(selectinload(PublicServiceUnitCost.source_reference))
                            .where(PublicServiceUnitCost.jurisdiction_id.in_([jur.id, state_jur.id]))
                        )
                    ).scalars().all()
                    if allocs:
                        return {
                            "jurisdiction": _jurisdiction_to_dict(jur),
                            "allocations": [
                                {
                                    "cofog_code": a.cofog_code,
                                    "category_name": a.category_name,
                                    "share_pct": a.share_pct,
                                    "description": a.description,
                                    "governing_body": a.governing_body,
                                    "fiscal_year": a.fiscal_year,
                                    "source_reference": _source_to_dict(a.source_reference),
                                }
                                for a in allocs
                            ],
                            "unit_costs": [
                                {
                                    "service_code": u.service_code,
                                    "service_name": u.service_name,
                                    "administrative_level": u.administrative_level.value,
                                    "cofog_code": u.cofog_code,
                                    "unit_name_singular": u.unit_name_singular,
                                    "unit_name_plural": u.unit_name_plural,
                                    "public_unit_cost_eur": u.public_unit_cost_eur,
                                    "private_market_unit_cost_eur": u.private_market_unit_cost_eur,
                                    "private_market_explanation": u.private_market_explanation,
                                    "civic_badge_code": u.civic_badge_code,
                                    "civic_badge_title": u.civic_badge_title,
                                    "governing_body": u.governing_body,
                                    "fiscal_year": u.fiscal_year,
                                    "source_reference": _source_to_dict(u.source_reference),
                                }
                                for u in units
                            ],
                        }
            except Exception:
                if not self.settings.use_catalog_fallback:
                    raise
        return get_catalog_budget_overview(jurisdiction_code)

    async def get_health_life_episodes(self) -> list[dict[str, Any]]:
        """Return the catalog of high-impact health life episodes with official source citations."""
        return get_catalog_health_life_episodes()
