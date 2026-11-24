"""Pydantic v2 schemas for COFOG allocation, tangible service units and civic badges."""

from __future__ import annotations

from decimal import Decimal
from typing import Literal

from pydantic import BaseModel

from app.schemas.common import SourceReferenceDTO


class CofogAllocationRowDTO(BaseModel):
    administrative_level: Literal["STATE", "AUTONOMOUS_COMMUNITY", "MUNICIPALITY"]
    jurisdiction_name: str
    cofog_code: str
    category_name: str
    share_pct: Decimal
    allocated_eur: Decimal
    description: str
    governing_body: str
    fiscal_year: str
    source_reference: SourceReferenceDTO


class CofogBreakdownDTO(BaseModel):
    state: list[CofogAllocationRowDTO]
    autonomous_community: list[CofogAllocationRowDTO]
    municipality: list[CofogAllocationRowDTO]


class TangibleUnitDTO(BaseModel):
    service_code: str
    service_name: str
    administrative_level: Literal["STATE", "AUTONOMOUS_COMMUNITY", "MUNICIPALITY"]
    cofog_code: str
    allocated_pool_eur: Decimal
    public_unit_cost_eur: Decimal
    units_financed: float
    equivalent_months: float | None = None
    unit_label: str
    civic_badge_code: str
    governing_body: str
    fiscal_year: str
    source_reference: SourceReferenceDTO


class CivicBadgeDTO(BaseModel):
    code: str
    title: str
    description: str
    icon: str
    threshold_eur: Decimal
    allocated_eur: Decimal
    unlocked: bool
    progress_pct: float
    is_top_impact: bool


class TangibleImpactDTO(BaseModel):
    cofog_breakdown: CofogBreakdownDTO
    tangible_units: list[TangibleUnitDTO]
    civic_badges: list[CivicBadgeDTO]
    unlocked_badge_codes: list[str]
