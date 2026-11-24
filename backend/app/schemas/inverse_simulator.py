"""Pydantic v2 schemas for the Inverse Simulator ('Public vs. Private Market')."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, Field

from app.schemas.common import SourceReferenceDTO


class FamilyUsageDTO(BaseModel):
    primary_care_visits_per_year: int = Field(default=4, ge=0, le=100)
    er_visits_per_year: int = Field(default=1, ge=0, le=50)
    hospital_days_per_year: int = Field(default=0, ge=0, le=365)
    school_children_count: int = Field(default=1, ge=0, le=15)
    household_members_municipal_services: int = Field(default=2, ge=1, le=15)
    uses_public_transport_and_roads: bool = True


class InverseSimulationRequestDTO(BaseModel):
    municipality_code: str = Field(..., examples=["ES-IB-PALMA", "ES-AN-GRANADA"])
    total_taxes_paid_eur: Decimal = Field(..., ge=0)
    family_usage: FamilyUsageDTO = Field(default_factory=FamilyUsageDTO)


class InverseLineItemDTO(BaseModel):
    service_code: str
    service_name: str
    quantity: int
    unit_label: str
    private_unit_cost_eur: Decimal
    private_total_eur: Decimal
    public_unit_cost_eur: Decimal
    public_equivalent_eur: Decimal
    explanation: str
    governing_body: str
    fiscal_year: str
    source_reference: SourceReferenceDTO


class InverseSimulationResponseDTO(BaseModel):
    total_taxes_paid_eur: Decimal
    private_market_total_eur: Decimal
    public_cost_equivalent_eur: Decimal
    net_household_balance_eur: Decimal
    private_to_tax_ratio: float | None = None
    verdict_summary: str
    line_items: list[InverseLineItemDTO]


class PostpartumGapNoteDTO(BaseModel):
    title: str
    description: str


class HealthLifeEpisodeDTO(BaseModel):
    id: str
    title: str
    category: str
    clinical_code: str
    stay_days: int
    public_cost_eur: Decimal
    private_market_cost_eur: Decimal
    short_description: str
    clinical_details: list[str]
    postpartum_gap_note: PostpartumGapNoteDTO | None = None
    badge_icon: str
    governing_body: str
    fiscal_year: str
    source_reference: SourceReferenceDTO
