"""SQLAlchemy 2.0 model for extensible Spanish territorial hierarchy and governance."""

from __future__ import annotations

import enum
import uuid

from sqlalchemy import CheckConstraint, Enum as SQLEnum, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.source_reference import SourceReference


class JurisdictionLevel(str, enum.Enum):
    """Administrative tier in the Spanish territorial fiscal structure."""

    STATE = "STATE"
    AUTONOMOUS_COMMUNITY = "AUTONOMOUS_COMMUNITY"
    MUNICIPALITY = "MUNICIPALITY"


class Jurisdiction(Base):
    """Hierarchical territorial entity (State -> Autonomous Community -> Municipality)."""

    __tablename__ = "jurisdictions"
    __table_args__ = (
        CheckConstraint(
            "(level = 'STATE' AND parent_id IS NULL) OR "
            "(level IN ('AUTONOMOUS_COMMUNITY', 'MUNICIPALITY') AND parent_id IS NOT NULL)",
            name="chk_hierarchy_root",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    parent_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("jurisdictions.id", ondelete="RESTRICT"), nullable=True
    )
    code: Mapped[str] = mapped_column(String(32), unique=True, nullable=False, index=True)
    ine_code: Mapped[str | None] = mapped_column(String(10), nullable=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    level: Mapped[JurisdictionLevel] = mapped_column(
        SQLEnum(JurisdictionLevel, name="jurisdiction_level"), nullable=False
    )
    governing_body: Mapped[str] = mapped_column(String(255), nullable=False)
    fiscal_year: Mapped[str] = mapped_column(String(15), nullable=False, default="2025/2026")
    population: Mapped[int | None] = mapped_column(Integer, nullable=True)
    source_reference_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("source_references.id"), nullable=False
    )

    parent: Mapped[Jurisdiction | None] = relationship(
        "Jurisdiction", remote_side=[id], back_populates="children"
    )
    children: Mapped[list[Jurisdiction]] = relationship(
        "Jurisdiction", back_populates="parent"
    )
    source_reference: Mapped[SourceReference] = relationship("SourceReference", lazy="selectin")
