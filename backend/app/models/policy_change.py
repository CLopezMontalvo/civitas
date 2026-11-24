"""SQLAlchemy 2.0 model for empirical and legal tax policy changes (2025/2026)."""

from __future__ import annotations

import uuid

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.source_reference import SourceReference


class TaxPolicyChange(Base):
    """Verifiable tax policy modification with empirical and legal justification."""

    __tablename__ = "tax_policy_changes"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    jurisdiction_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("jurisdictions.id"), nullable=False, index=True
    )
    code: Mapped[str] = mapped_column(String(60), unique=True, nullable=False)
    title: Mapped[str] = mapped_column(String(220), nullable=False)
    affected_tax: Mapped[str] = mapped_column(String(100), nullable=False)
    legal_instrument: Mapped[str] = mapped_column(String(150), nullable=False)
    change_description: Mapped[str] = mapped_column(Text, nullable=False)
    empirical_justification: Mapped[str] = mapped_column(Text, nullable=False)
    impact_category: Mapped[str] = mapped_column(String(50), nullable=False)
    governing_body: Mapped[str] = mapped_column(String(255), nullable=False)
    fiscal_year: Mapped[str] = mapped_column(String(15), nullable=False, default="2025/2026")
    source_reference_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("source_references.id"), nullable=False
    )

    source_reference: Mapped[SourceReference] = relationship("SourceReference", lazy="selectin")
