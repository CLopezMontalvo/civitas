"""SQLAlchemy 2.0 models for IRPF, Social Security, RETA, indirect taxes, municipal ordinances and INE baselines."""

from __future__ import annotations

import uuid
from decimal import Decimal
from typing import Any

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Numeric,
    SmallInteger,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.source_reference import SourceReference


class IrpfBracket(Base):
    """Progressive IRPF bracket (State general or Autonomous Community scale)."""

    __tablename__ = "irpf_brackets"
    __table_args__ = (
        UniqueConstraint("jurisdiction_id", "fiscal_year", "bracket_order", name="uq_irpf_bracket"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    jurisdiction_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("jurisdictions.id"), nullable=False, index=True
    )
    bracket_order: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    min_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    max_amount: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
    marginal_rate: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    governing_body: Mapped[str] = mapped_column(String(255), nullable=False)
    fiscal_year: Mapped[str] = mapped_column(String(15), nullable=False, default="2025/2026")
    source_reference_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("source_references.id"), nullable=False
    )

    source_reference: Mapped[SourceReference] = relationship("SourceReference", lazy="selectin")


class IrpfParameter(Base):
    """Normative IRPF allowances, reductions (Art. 20 / RDL 2/2026) and personal/family minimums."""

    __tablename__ = "irpf_parameters"
    __table_args__ = (
        UniqueConstraint("jurisdiction_id", "fiscal_year", "parameter_key", name="uq_irpf_param"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    jurisdiction_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("jurisdictions.id"), nullable=False, index=True
    )
    parameter_key: Mapped[str] = mapped_column(String(80), nullable=False)
    parameter_value: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    rule_metadata: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False, default=dict)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    governing_body: Mapped[str] = mapped_column(String(255), nullable=False)
    fiscal_year: Mapped[str] = mapped_column(String(15), nullable=False, default="2025/2026")
    source_reference_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("source_references.id"), nullable=False
    )

    source_reference: Mapped[SourceReference] = relationship("SourceReference", lazy="selectin")


class SocialSecurityRate(Base):
    """General Regime Social Security worker contribution percentages and monthly base limits."""

    __tablename__ = "social_security_rates"
    __table_args__ = (
        UniqueConstraint("jurisdiction_id", "fiscal_year", "contract_type", name="uq_ss_rate"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    jurisdiction_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("jurisdictions.id"), nullable=False
    )
    contract_type: Mapped[str] = mapped_column(String(30), nullable=False)
    common_contingencies_worker_pct: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    unemployment_worker_pct: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    professional_training_worker_pct: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    mei_worker_pct: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    min_monthly_base_eur: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    max_monthly_base_eur: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    governing_body: Mapped[str] = mapped_column(String(255), nullable=False)
    fiscal_year: Mapped[str] = mapped_column(String(15), nullable=False, default="2025/2026")
    source_reference_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("source_references.id"), nullable=False
    )

    source_reference: Mapped[SourceReference] = relationship("SourceReference", lazy="selectin")


class RetaBracket(Base):
    """Self-employed (RETA) 15 contribution brackets by real net monthly income (RDL 13/2022)."""

    __tablename__ = "reta_brackets"
    __table_args__ = (
        CheckConstraint("bracket_number BETWEEN 1 AND 15", name="chk_reta_bracket_1_15"),
        UniqueConstraint("jurisdiction_id", "fiscal_year", "bracket_number", name="uq_reta_bracket"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    jurisdiction_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("jurisdictions.id"), nullable=False
    )
    bracket_number: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    table_type: Mapped[str] = mapped_column(String(20), nullable=False)
    min_monthly_net_income: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    max_monthly_net_income: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)
    min_contribution_base: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    max_contribution_base: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    contribution_rate_pct: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    min_monthly_quota_eur: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    governing_body: Mapped[str] = mapped_column(String(255), nullable=False)
    fiscal_year: Mapped[str] = mapped_column(String(15), nullable=False, default="2025/2026")
    source_reference_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("source_references.id"), nullable=False
    )

    source_reference: Mapped[SourceReference] = relationship("SourceReference", lazy="selectin")


class IndirectTax(Base):
    """VAT (Ley 37/1992) and Excise Duties (Ley 38/1992) with Ley 22/2009 territorial cession."""

    __tablename__ = "indirect_taxes"
    __table_args__ = (
        CheckConstraint("state_share_pct + autonomous_share_pct = 100.00", name="chk_shares_sum_100"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    jurisdiction_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("jurisdictions.id"), nullable=False
    )
    tax_code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    tax_category: Mapped[str] = mapped_column(String(30), nullable=False)
    display_name: Mapped[str] = mapped_column(String(150), nullable=False)
    calculation_method: Mapped[str] = mapped_column(String(30), nullable=False)
    rate_value: Mapped[Decimal] = mapped_column(Numeric(12, 8), nullable=False)
    state_share_pct: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    autonomous_share_pct: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    governing_body: Mapped[str] = mapped_column(String(255), nullable=False)
    fiscal_year: Mapped[str] = mapped_column(String(15), nullable=False, default="2025/2026")
    source_reference_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("source_references.id"), nullable=False
    )

    source_reference: Mapped[SourceReference] = relationship("SourceReference", lazy="selectin")


class MunicipalOrdinance(Base):
    """Municipal fiscal ordinances for urban IBI and IVTM across pilot cities."""

    __tablename__ = "municipal_ordinances"
    __table_args__ = (
        UniqueConstraint(
            "jurisdiction_id", "fiscal_year", "tax_type", "bracket_code", name="uq_municipal_ordinance"
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    jurisdiction_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("jurisdictions.id"), nullable=False, index=True
    )
    tax_type: Mapped[str] = mapped_column(String(30), nullable=False)
    bracket_code: Mapped[str] = mapped_column(String(40), nullable=False)
    display_label: Mapped[str] = mapped_column(String(150), nullable=False)
    tax_rate_pct: Mapped[Decimal | None] = mapped_column(Numeric(6, 4), nullable=True)
    fixed_annual_quota_eur: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)
    default_reference_base_eur: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
    governing_body: Mapped[str] = mapped_column(String(255), nullable=False)
    fiscal_year: Mapped[str] = mapped_column(String(15), nullable=False, default="2025/2026")
    source_reference_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("source_references.id"), nullable=False
    )

    source_reference: Mapped[SourceReference] = relationship("SourceReference", lazy="selectin")


class IneConsumptionBaseline(Base):
    """Statistical default consumption profiles based on INE Household Budget Survey (EPF)."""

    __tablename__ = "ine_consumption_baselines"
    __table_args__ = (
        UniqueConstraint(
            "jurisdiction_id", "fiscal_year", "taxpayer_profile", name="uq_ine_consumption_baseline"
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    jurisdiction_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("jurisdictions.id"), nullable=False
    )
    taxpayer_profile: Mapped[str] = mapped_column(String(40), nullable=False)
    annual_spend_vat_general_eur: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    annual_spend_vat_reduced_eur: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    annual_spend_vat_super_reduced_eur: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    annual_fuel_liters: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    annual_electricity_bill_eur: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    annual_alcohol_tobacco_spend_eur: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    governing_body: Mapped[str] = mapped_column(String(255), nullable=False)
    fiscal_year: Mapped[str] = mapped_column(String(15), nullable=False, default="2025/2026")
    source_reference_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("source_references.id"), nullable=False
    )

    source_reference: Mapped[SourceReference] = relationship("SourceReference", lazy="selectin")
