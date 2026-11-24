"""SQLAlchemy 2.0 models for voluntary user accounts, saved history and anonymous GDPR metrics."""

from __future__ import annotations

import uuid
from datetime import datetime
from decimal import Decimal
from typing import Any

from sqlalchemy import DateTime, ForeignKey, Integer, Numeric, String, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class User(Base):
    """Voluntary registered citizen account (simulation remains 100% usable anonymously)."""

    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    preferred_municipality_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("jurisdictions.id"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    simulations: Mapped[list[SavedSimulation]] = relationship(
        "SavedSimulation", back_populates="user", cascade="all, delete-orphan"
    )


class SavedSimulation(Base):
    """Persisted simulation history for authenticated voluntary accounts."""

    __tablename__ = "saved_simulations"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    municipality_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("jurisdictions.id"), nullable=False
    )
    fiscal_year: Mapped[str] = mapped_column(String(15), nullable=False, default="2025/2026")
    taxpayer_profile: Mapped[str] = mapped_column(String(40), nullable=False)
    input_payload: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    result_payload: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    unlocked_badges: Mapped[list[dict[str, Any]]] = mapped_column(JSONB, nullable=False, default=list)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    user: Mapped[User] = relationship("User", back_populates="simulations")


class AnonymousAggregatedMetric(Base):
    """PII-free statistical counter aggregated by municipality, profile and income bracket."""

    __tablename__ = "anonymous_aggregated_metrics"
    __table_args__ = (
        UniqueConstraint(
            "municipality_id",
            "fiscal_year",
            "taxpayer_profile",
            "income_bracket_label",
            name="uq_anon_metric",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    municipality_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("jurisdictions.id"), nullable=False
    )
    fiscal_year: Mapped[str] = mapped_column(String(15), nullable=False, default="2025/2026")
    taxpayer_profile: Mapped[str] = mapped_column(String(40), nullable=False)
    income_bracket_label: Mapped[str] = mapped_column(String(40), nullable=False)
    simulations_count: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    avg_total_tax_eur: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    avg_effective_rate_pct: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )
