"""Idempotent PostgreSQL 16 seeder for the 2025/2026 Spanish fiscal & budget dataset."""

from __future__ import annotations

import asyncio
import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_engine, get_session_factory
from app.models import (
    BudgetAllocation,
    IndirectTax,
    IneConsumptionBaseline,
    IrpfBracket,
    IrpfParameter,
    Jurisdiction,
    JurisdictionLevel,
    MunicipalOrdinance,
    PublicServiceUnitCost,
    RetaBracket,
    SocialSecurityRate,
    SourceReference,
    TaxPolicyChange,
)
from app.seeds.fiscal_catalog_2025_2026 import (
    BUDGET_ALLOCATIONS,
    FISCAL_YEAR,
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


async def seed_all(session: AsyncSession) -> None:
    """Idempotently upsert all source references, jurisdictions, tax rules and budgets."""
    # 1. Source references
    for ref in SOURCE_REFERENCES:
        stmt = (
            pg_insert(SourceReference)
            .values(id=uuid.uuid4(), **ref)
            .on_conflict_do_update(
                index_elements=["code"],
                set_={
                    "title": ref["title"],
                    "legal_citation": ref["legal_citation"],
                    "official_url": ref["official_url"],
                    "publisher": ref["publisher"],
                    "fiscal_year": ref["fiscal_year"],
                },
            )
        )
        await session.execute(stmt)
    await session.flush()

    source_rows = (await session.execute(select(SourceReference))).scalars().all()
    source_id_by_code = {row.code: row.id for row in source_rows}

    # 2. Jurisdictions (ordered State -> CCAA -> Municipality)
    for jur in JURISDICTIONS:
        parent_id: uuid.UUID | None = None
        if jur["parent_code"] is not None:
            parent_row = (
                await session.execute(
                    select(Jurisdiction).where(Jurisdiction.code == jur["parent_code"])
                )
            ).scalar_one()
            parent_id = parent_row.id

        values: dict[str, Any] = {
            "id": uuid.uuid4(),
            "parent_id": parent_id,
            "code": jur["code"],
            "ine_code": jur["ine_code"],
            "name": jur["name"],
            "level": JurisdictionLevel(jur["level"]),
            "governing_body": jur["governing_body"],
            "fiscal_year": jur["fiscal_year"],
            "population": jur["population"],
            "source_reference_id": source_id_by_code[jur["source_code"]],
        }
        stmt = (
            pg_insert(Jurisdiction)
            .values(**values)
            .on_conflict_do_update(
                index_elements=["code"],
                set_={
                    "parent_id": values["parent_id"],
                    "ine_code": values["ine_code"],
                    "name": values["name"],
                    "level": values["level"],
                    "governing_body": values["governing_body"],
                    "fiscal_year": values["fiscal_year"],
                    "population": values["population"],
                    "source_reference_id": values["source_reference_id"],
                },
            )
        )
        await session.execute(stmt)
        await session.flush()

    jur_rows = (await session.execute(select(Jurisdiction))).scalars().all()
    jur_id_by_code = {row.code: row.id for row in jur_rows}

    # 3. IRPF Brackets
    for jur_code, brackets in IRPF_BRACKETS.items():
        jur_id = jur_id_by_code[jur_code]
        for b in brackets:
            stmt = (
                pg_insert(IrpfBracket)
                .values(
                    id=uuid.uuid4(),
                    jurisdiction_id=jur_id,
                    bracket_order=b["bracket_order"],
                    min_amount=b["min_amount"],
                    max_amount=b["max_amount"],
                    marginal_rate=b["marginal_rate"],
                    governing_body=b["governing_body"],
                    fiscal_year=FISCAL_YEAR,
                    source_reference_id=source_id_by_code[b["source_code"]],
                )
                .on_conflict_do_update(
                    constraint="uq_irpf_bracket",
                    set_={
                        "min_amount": b["min_amount"],
                        "max_amount": b["max_amount"],
                        "marginal_rate": b["marginal_rate"],
                        "governing_body": b["governing_body"],
                        "source_reference_id": source_id_by_code[b["source_code"]],
                    },
                )
            )
            await session.execute(stmt)

    # 4. IRPF Parameters
    for param in IRPF_PARAMETERS:
        jur_id = jur_id_by_code[param["jurisdiction_code"]]
        stmt = (
            pg_insert(IrpfParameter)
            .values(
                id=uuid.uuid4(),
                jurisdiction_id=jur_id,
                parameter_key=param["parameter_key"],
                parameter_value=param["parameter_value"],
                rule_metadata=param["rule_metadata"],
                description=param["description"],
                governing_body=param["governing_body"],
                fiscal_year=FISCAL_YEAR,
                source_reference_id=source_id_by_code[param["source_code"]],
            )
            .on_conflict_do_update(
                constraint="uq_irpf_param",
                set_={
                    "parameter_value": param["parameter_value"],
                    "rule_metadata": param["rule_metadata"],
                    "description": param["description"],
                    "governing_body": param["governing_body"],
                    "source_reference_id": source_id_by_code[param["source_code"]],
                },
            )
        )
        await session.execute(stmt)

    # 5. Social Security Rates
    for ss in SOCIAL_SECURITY_RATES:
        jur_id = jur_id_by_code[ss["jurisdiction_code"]]
        stmt = (
            pg_insert(SocialSecurityRate)
            .values(
                id=uuid.uuid4(),
                jurisdiction_id=jur_id,
                contract_type=ss["contract_type"],
                common_contingencies_worker_pct=ss["common_contingencies_worker_pct"],
                unemployment_worker_pct=ss["unemployment_worker_pct"],
                professional_training_worker_pct=ss["professional_training_worker_pct"],
                mei_worker_pct=ss["mei_worker_pct"],
                min_monthly_base_eur=ss["min_monthly_base_eur"],
                max_monthly_base_eur=ss["max_monthly_base_eur"],
                governing_body=ss["governing_body"],
                fiscal_year=FISCAL_YEAR,
                source_reference_id=source_id_by_code[ss["source_code"]],
            )
            .on_conflict_do_update(
                constraint="uq_ss_rate",
                set_={
                    "common_contingencies_worker_pct": ss["common_contingencies_worker_pct"],
                    "unemployment_worker_pct": ss["unemployment_worker_pct"],
                    "professional_training_worker_pct": ss["professional_training_worker_pct"],
                    "mei_worker_pct": ss["mei_worker_pct"],
                    "min_monthly_base_eur": ss["min_monthly_base_eur"],
                    "max_monthly_base_eur": ss["max_monthly_base_eur"],
                    "governing_body": ss["governing_body"],
                    "source_reference_id": source_id_by_code[ss["source_code"]],
                },
            )
        )
        await session.execute(stmt)

    # 6. RETA 15 Brackets
    es_id = jur_id_by_code["ES"]
    tgss_src_id = source_id_by_code["BOE-RDL-13-2022-RETA"]
    tgss_body = "Gobierno de España — Tesorería General de la Seguridad Social (TGSS - Import@ss)"
    for reta in RETA_BRACKETS:
        stmt = (
            pg_insert(RetaBracket)
            .values(
                id=uuid.uuid4(),
                jurisdiction_id=es_id,
                bracket_number=reta["bracket_number"],
                table_type=reta["table_type"],
                min_monthly_net_income=reta["min_monthly_net_income"],
                max_monthly_net_income=reta["max_monthly_net_income"],
                min_contribution_base=reta["min_contribution_base"],
                max_contribution_base=reta["max_contribution_base"],
                contribution_rate_pct=reta["contribution_rate_pct"],
                min_monthly_quota_eur=reta["min_monthly_quota_eur"],
                governing_body=tgss_body,
                fiscal_year=FISCAL_YEAR,
                source_reference_id=tgss_src_id,
            )
            .on_conflict_do_update(
                constraint="uq_reta_bracket",
                set_={
                    "table_type": reta["table_type"],
                    "min_monthly_net_income": reta["min_monthly_net_income"],
                    "max_monthly_net_income": reta["max_monthly_net_income"],
                    "min_contribution_base": reta["min_contribution_base"],
                    "max_contribution_base": reta["max_contribution_base"],
                    "contribution_rate_pct": reta["contribution_rate_pct"],
                    "min_monthly_quota_eur": reta["min_monthly_quota_eur"],
                    "governing_body": tgss_body,
                    "source_reference_id": tgss_src_id,
                },
            )
        )
        await session.execute(stmt)

    # 7. Indirect Taxes
    for itax in INDIRECT_TAXES:
        stmt = (
            pg_insert(IndirectTax)
            .values(
                id=uuid.uuid4(),
                jurisdiction_id=jur_id_by_code[itax["jurisdiction_code"]],
                tax_code=itax["tax_code"],
                tax_category=itax["tax_category"],
                display_name=itax["display_name"],
                calculation_method=itax["calculation_method"],
                rate_value=itax["rate_value"],
                state_share_pct=itax["state_share_pct"],
                autonomous_share_pct=itax["autonomous_share_pct"],
                governing_body=itax["governing_body"],
                fiscal_year=FISCAL_YEAR,
                source_reference_id=source_id_by_code[itax["source_code"]],
            )
            .on_conflict_do_update(
                index_elements=["tax_code"],
                set_={
                    "tax_category": itax["tax_category"],
                    "display_name": itax["display_name"],
                    "calculation_method": itax["calculation_method"],
                    "rate_value": itax["rate_value"],
                    "state_share_pct": itax["state_share_pct"],
                    "autonomous_share_pct": itax["autonomous_share_pct"],
                    "governing_body": itax["governing_body"],
                    "source_reference_id": source_id_by_code[itax["source_code"]],
                },
            )
        )
        await session.execute(stmt)

    # 8. Municipal Ordinances
    for ord_item in MUNICIPAL_ORDINANCES:
        stmt = (
            pg_insert(MunicipalOrdinance)
            .values(
                id=uuid.uuid4(),
                jurisdiction_id=jur_id_by_code[ord_item["jurisdiction_code"]],
                tax_type=ord_item["tax_type"],
                bracket_code=ord_item["bracket_code"],
                display_label=ord_item["display_label"],
                tax_rate_pct=ord_item["tax_rate_pct"],
                fixed_annual_quota_eur=ord_item["fixed_annual_quota_eur"],
                default_reference_base_eur=ord_item["default_reference_base_eur"],
                governing_body=ord_item["governing_body"],
                fiscal_year=FISCAL_YEAR,
                source_reference_id=source_id_by_code[ord_item["source_code"]],
            )
            .on_conflict_do_update(
                constraint="uq_municipal_ordinance",
                set_={
                    "display_label": ord_item["display_label"],
                    "tax_rate_pct": ord_item["tax_rate_pct"],
                    "fixed_annual_quota_eur": ord_item["fixed_annual_quota_eur"],
                    "default_reference_base_eur": ord_item["default_reference_base_eur"],
                    "governing_body": ord_item["governing_body"],
                    "source_reference_id": source_id_by_code[ord_item["source_code"]],
                },
            )
        )
        await session.execute(stmt)

    # 9. INE Consumption Baselines
    for baseline in INE_CONSUMPTION_BASELINES:
        stmt = (
            pg_insert(IneConsumptionBaseline)
            .values(
                id=uuid.uuid4(),
                jurisdiction_id=jur_id_by_code[baseline["jurisdiction_code"]],
                taxpayer_profile=baseline["taxpayer_profile"],
                annual_spend_vat_general_eur=baseline["annual_spend_vat_general_eur"],
                annual_spend_vat_reduced_eur=baseline["annual_spend_vat_reduced_eur"],
                annual_spend_vat_super_reduced_eur=baseline["annual_spend_vat_super_reduced_eur"],
                annual_fuel_liters=baseline["annual_fuel_liters"],
                annual_electricity_bill_eur=baseline["annual_electricity_bill_eur"],
                annual_alcohol_tobacco_spend_eur=baseline["annual_alcohol_tobacco_spend_eur"],
                governing_body=baseline["governing_body"],
                fiscal_year=FISCAL_YEAR,
                source_reference_id=source_id_by_code[baseline["source_code"]],
            )
            .on_conflict_do_update(
                constraint="uq_ine_consumption_baseline",
                set_={
                    "annual_spend_vat_general_eur": baseline["annual_spend_vat_general_eur"],
                    "annual_spend_vat_reduced_eur": baseline["annual_spend_vat_reduced_eur"],
                    "annual_spend_vat_super_reduced_eur": baseline["annual_spend_vat_super_reduced_eur"],
                    "annual_fuel_liters": baseline["annual_fuel_liters"],
                    "annual_electricity_bill_eur": baseline["annual_electricity_bill_eur"],
                    "annual_alcohol_tobacco_spend_eur": baseline["annual_alcohol_tobacco_spend_eur"],
                    "governing_body": baseline["governing_body"],
                    "source_reference_id": source_id_by_code[baseline["source_code"]],
                },
            )
        )
        await session.execute(stmt)

    # 10. Tax Policy Changes
    for change in TAX_POLICY_CHANGES:
        stmt = (
            pg_insert(TaxPolicyChange)
            .values(
                id=uuid.uuid4(),
                jurisdiction_id=jur_id_by_code[change["jurisdiction_code"]],
                code=change["code"],
                title=change["title"],
                affected_tax=change["affected_tax"],
                legal_instrument=change["legal_instrument"],
                change_description=change["change_description"],
                empirical_justification=change["empirical_justification"],
                impact_category=change["impact_category"],
                governing_body=change["governing_body"],
                fiscal_year=FISCAL_YEAR,
                source_reference_id=source_id_by_code[change["source_code"]],
            )
            .on_conflict_do_update(
                index_elements=["code"],
                set_={
                    "title": change["title"],
                    "affected_tax": change["affected_tax"],
                    "legal_instrument": change["legal_instrument"],
                    "change_description": change["change_description"],
                    "empirical_justification": change["empirical_justification"],
                    "impact_category": change["impact_category"],
                    "governing_body": change["governing_body"],
                    "source_reference_id": source_id_by_code[change["source_code"]],
                },
            )
        )
        await session.execute(stmt)

    # 11. Budget Allocations (COFOG)
    for alloc in BUDGET_ALLOCATIONS:
        stmt = (
            pg_insert(BudgetAllocation)
            .values(
                id=uuid.uuid4(),
                jurisdiction_id=jur_id_by_code[alloc["jurisdiction_code"]],
                cofog_code=alloc["cofog_code"],
                category_name=alloc["category_name"],
                share_pct=alloc["share_pct"],
                description=alloc["description"],
                governing_body=alloc["governing_body"],
                fiscal_year=FISCAL_YEAR,
                source_reference_id=source_id_by_code[alloc["source_code"]],
            )
            .on_conflict_do_update(
                constraint="uq_budget_cofog",
                set_={
                    "category_name": alloc["category_name"],
                    "share_pct": alloc["share_pct"],
                    "description": alloc["description"],
                    "governing_body": alloc["governing_body"],
                    "source_reference_id": source_id_by_code[alloc["source_code"]],
                },
            )
        )
        await session.execute(stmt)

    # 12. Public Service Unit Costs
    for svc in PUBLIC_SERVICE_UNIT_COSTS:
        stmt = (
            pg_insert(PublicServiceUnitCost)
            .values(
                id=uuid.uuid4(),
                jurisdiction_id=jur_id_by_code[svc["jurisdiction_code"]],
                service_code=svc["service_code"],
                service_name=svc["service_name"],
                administrative_level=JurisdictionLevel(svc["administrative_level"]),
                cofog_code=svc["cofog_code"],
                unit_name_singular=svc["unit_name_singular"],
                unit_name_plural=svc["unit_name_plural"],
                public_unit_cost_eur=svc["public_unit_cost_eur"],
                private_market_unit_cost_eur=svc["private_market_unit_cost_eur"],
                private_market_explanation=svc["private_market_explanation"],
                civic_badge_code=svc["civic_badge_code"],
                civic_badge_title=svc["civic_badge_title"],
                governing_body=svc["governing_body"],
                fiscal_year=FISCAL_YEAR,
                source_reference_id=source_id_by_code[svc["source_code"]],
            )
            .on_conflict_do_update(
                index_elements=["service_code"],
                set_={
                    "service_name": svc["service_name"],
                    "administrative_level": JurisdictionLevel(svc["administrative_level"]),
                    "cofog_code": svc["cofog_code"],
                    "unit_name_singular": svc["unit_name_singular"],
                    "unit_name_plural": svc["unit_name_plural"],
                    "public_unit_cost_eur": svc["public_unit_cost_eur"],
                    "private_market_unit_cost_eur": svc["private_market_unit_cost_eur"],
                    "private_market_explanation": svc["private_market_explanation"],
                    "civic_badge_code": svc["civic_badge_code"],
                    "civic_badge_title": svc["civic_badge_title"],
                    "governing_body": svc["governing_body"],
                    "source_reference_id": source_id_by_code[svc["source_code"]],
                },
            )
        )
        await session.execute(stmt)

    await session.commit()


async def main() -> None:
    """CLI entrypoint for seeding PostgreSQL 16."""
    factory = get_session_factory()
    async with factory() as session:
        await seed_all(session)
    await get_engine().dispose()
    print(f"CIVITAS seed {FISCAL_YEAR} completed successfully.")


if __name__ == "__main__":
    asyncio.run(main())
