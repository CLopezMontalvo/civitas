"""Async repository for voluntary user accounts, saved history and PII-free metrics."""

from __future__ import annotations

import uuid
from decimal import Decimal
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import AnonymousAggregatedMetric, Jurisdiction, SavedSimulation, User
from app.services.tax_engine.money import quantize_eur, to_decimal


def _classify_income_bracket(gross_annual_income: Decimal) -> str:
    if gross_annual_income < Decimal("15000"):
        return "0-15k"
    if gross_annual_income < Decimal("30000"):
        return "15k-30k"
    if gross_annual_income < Decimal("60000"):
        return "30k-60k"
    return "60k+"


class UserSimulationRepository:
    """Handles voluntary user persistence and GDPR-safe anonymous metric aggregation."""

    def __init__(self, session: AsyncSession | None = None) -> None:
        self.session = session

    async def record_anonymous_metric(
        self,
        municipality_code: str,
        fiscal_year: str,
        taxpayer_profile: str,
        gross_annual_income: Decimal,
        total_taxes_eur: Decimal,
        effective_rate_pct: Decimal,
    ) -> None:
        """Upsert an anonymized, aggregated statistical counter with zero PII."""
        if self.session is None:
            return
        try:
            jur = (
                await self.session.execute(
                    select(Jurisdiction).where(Jurisdiction.code == municipality_code)
                )
            ).scalar_one_or_none()
            if jur is None:
                return

            bracket = _classify_income_bracket(to_decimal(gross_annual_income))
            tax_val = quantize_eur(total_taxes_eur)
            rate_val = quantize_eur(effective_rate_pct)

            tbl = AnonymousAggregatedMetric.__table__
            stmt = (
                pg_insert(AnonymousAggregatedMetric)
                .values(
                    id=uuid.uuid4(),
                    municipality_id=jur.id,
                    fiscal_year=fiscal_year,
                    taxpayer_profile=taxpayer_profile,
                    income_bracket_label=bracket,
                    simulations_count=1,
                    avg_total_tax_eur=tax_val,
                    avg_effective_rate_pct=rate_val,
                )
                .on_conflict_do_update(
                    constraint="uq_anon_metric",
                    set_={
                        "avg_total_tax_eur": func.round(
                            (
                                (tbl.c.avg_total_tax_eur * tbl.c.simulations_count) + tax_val
                            )
                            / (tbl.c.simulations_count + 1),
                            2,
                        ),
                        "avg_effective_rate_pct": func.round(
                            (
                                (tbl.c.avg_effective_rate_pct * tbl.c.simulations_count) + rate_val
                            )
                            / (tbl.c.simulations_count + 1),
                            2,
                        ),
                        "simulations_count": tbl.c.simulations_count + 1,
                        "updated_at": func.now(),
                    },
                )
            )
            await self.session.execute(stmt)
            await self.session.commit()
        except Exception:
            await self.session.rollback()

    async def get_user_by_email(self, email: str) -> User | None:
        if self.session is None:
            return None
        return (
            await self.session.execute(select(User).where(User.email == email.lower().strip()))
        ).scalar_one_or_none()

    async def get_user_by_id(self, user_id: uuid.UUID) -> User | None:
        if self.session is None:
            return None
        return (await self.session.execute(select(User).where(User.id == user_id))).scalar_one_or_none()

    async def create_user(
        self, email: str, password_hash: str, preferred_municipality_code: str | None = None
    ) -> User:
        if self.session is None:
            raise RuntimeError("Database session required for user registration")
        pref_id: uuid.UUID | None = None
        if preferred_municipality_code:
            jur = (
                await self.session.execute(
                    select(Jurisdiction).where(Jurisdiction.code == preferred_municipality_code)
                )
            ).scalar_one_or_none()
            if jur is not None:
                pref_id = jur.id

        user = User(
            id=uuid.uuid4(),
            email=email.lower().strip(),
            password_hash=password_hash,
            preferred_municipality_id=pref_id,
        )
        self.session.add(user)
        await self.session.commit()
        await self.session.refresh(user)
        return user

    async def save_user_simulation(
        self,
        user_id: uuid.UUID,
        municipality_code: str,
        fiscal_year: str,
        taxpayer_profile: str,
        input_payload: dict[str, Any],
        result_payload: dict[str, Any],
        unlocked_badges: list[str],
    ) -> SavedSimulation:
        if self.session is None:
            raise RuntimeError("Database session required for saving simulations")
        jur = (
            await self.session.execute(
                select(Jurisdiction).where(Jurisdiction.code == municipality_code)
            )
        ).scalar_one()
        record = SavedSimulation(
            id=uuid.uuid4(),
            user_id=user_id,
            municipality_id=jur.id,
            fiscal_year=fiscal_year,
            taxpayer_profile=taxpayer_profile,
            input_payload=input_payload,
            result_payload=result_payload,
            unlocked_badges=[{"code": code} for code in unlocked_badges],
        )
        self.session.add(record)
        await self.session.commit()
        await self.session.refresh(record)
        return record

    async def list_user_simulations(self, user_id: uuid.UUID) -> list[SavedSimulation]:
        if self.session is None:
            return []
        return list(
            (
                await self.session.execute(
                    select(SavedSimulation)
                    .where(SavedSimulation.user_id == user_id)
                    .order_by(SavedSimulation.created_at.desc())
                )
            )
            .scalars()
            .all()
        )
