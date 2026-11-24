"""SQLAlchemy 2.0 models for COFOG budget allocations and public service unit costs."""

from __future__ import annotations

import uuid
from decimal import Decimal

from sqlalchemy import Enum as SQLEnum, ForeignKey, Numeric, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.jurisdiction import JurisdictionLevel
from app.models.source_reference import SourceReference


class BudgetAllocation(Base):
    """Functional expenditure share (COFOG) for State, Autonomous Communities and Municipalities."""

    __tablename__ = "budget_allocations"
    __table_args__ = (
        UniqueConstraint("jurisdiction_id", "fiscal_year", "cofog_code", name="uq_budget_cofog"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    jurisdiction_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("jurisdictions.id"), nullable=False, index=True
    )
    cofog_code: Mapped[str] = mapped_column(String(10), nullable=False)
    category_name: Mapped[str] = mapped_column(String(150), nullable=False)
    share_pct: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    governing_body: Mapped[str] = mapped_column(String(255), nullable=False)
    fiscal_year: Mapped[str] = mapped_column(String(15), nullable=False, default="2025/2026")
    source_reference_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("source_references.id"), nullable=False
    )

    source_reference: Mapped[SourceReference] = relationship("SourceReference", lazy="selectin")


class PublicServiceUnitCost(Base):
    """Official unit cost of public services vs private market equivalents and civic badges."""

    __tablename__ = "public_service_unit_costs"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    jurisdiction_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("jurisdictions.id"), nullable=False, index=True
    )
    service_code: Mapped[str] = mapped_column(String(60), unique=True, nullable=False)
    service_name: Mapped[str] = mapped_column(String(180), nullable=False)
    administrative_level: Mapped[JurisdictionLevel] = mapped_column(
        SQLEnum(JurisdictionLevel, name="jurisdiction_level", create_type=False), nullable=False
    )
    cofog_code: Mapped[str] = mapped_column(String(10), nullable=False)
    unit_name_singular: Mapped[str] = mapped_column(String(80), nullable=False)
    unit_name_plural: Mapped[str] = mapped_column(String(80), nullable=False)
    public_unit_cost_eur: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    private_market_unit_cost_eur: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    private_market_explanation: Mapped[str] = mapped_column(Text, nullable=False)
    civic_badge_code: Mapped[str] = mapped_column(String(50), nullable=False)
    civic_badge_title: Mapped[str] = mapped_column(String(100), nullable=False)
    governing_body: Mapped[str] = mapped_column(String(255), nullable=False)
    fiscal_year: Mapped[str] = mapped_column(String(15), nullable=False, default="2025/2026")
    source_reference_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("source_references.id"), nullable=False
    )

    source_reference: Mapped[SourceReference] = relationship("SourceReference", lazy="selectin")
