"""Pydantic v2 schemas for multi-tier tax simulation calculation."""

from __future__ import annotations

from decimal import Decimal
from typing import Any, Literal

from pydantic import BaseModel, Field

from app.schemas.common import SourceReferenceDTO
from app.schemas.gamification import TangibleImpactDTO
from app.schemas.jurisdiction import TaxpayerProfileType


class ConsumptionInputDTO(BaseModel):
    annual_spend_vat_general_eur: Decimal = Field(default=Decimal("7800.00"), ge=0)
    annual_spend_vat_reduced_eur: Decimal = Field(default=Decimal("4600.00"), ge=0)
    annual_spend_vat_super_reduced_eur: Decimal = Field(default=Decimal("2200.00"), ge=0)
    annual_fuel_liters: Decimal = Field(default=Decimal("680.00"), ge=0)
    fuel_type: Literal["GASOLINE", "DIESEL"] = "GASOLINE"
    annual_electricity_bill_eur: Decimal = Field(default=Decimal("780.00"), ge=0)
    annual_alcohol_tobacco_spend_eur: Decimal = Field(default=Decimal("390.00"), ge=0)


class SimulationCalculateRequestDTO(BaseModel):
    municipality_code: str = Field(..., examples=["ES-IB-PALMA", "ES-AN-GRANADA"])
    taxpayer_profile: TaxpayerProfileType = "EMPLOYEE"
    gross_annual_income_eur: Decimal = Field(default=Decimal("28000.00"), ge=0)
    deductible_activity_expenses_eur: Decimal = Field(default=Decimal("0.00"), ge=0)
    contract_type: Literal["INDEFINITE", "TEMPORARY"] = "INDEFINITE"
    age: int = Field(default=35, ge=16, le=120)
    dependents_count: int = Field(default=0, ge=0, le=15)
    dependents_under_3: int = Field(default=0, ge=0, le=10)
    has_property: bool = True
    cadastral_value_eur: Decimal | None = Field(default=None, ge=0)
    vehicle_cvf_bracket: str = "CVF_8_11_99"
    consumption: ConsumptionInputDTO = Field(default_factory=ConsumptionInputDTO)


class TaxLineItemDTO(BaseModel):
    code: str
    label: str
    amount_eur: Decimal
    administrative_level: Literal["STATE", "AUTONOMOUS_COMMUNITY", "MUNICIPALITY"]
    governing_body: str
    fiscal_year: str
    source_reference: SourceReferenceDTO


class TierDistributionDTO(BaseModel):
    state_eur: Decimal
    autonomous_eur: Decimal
    municipal_eur: Decimal
    total_taxes_eur: Decimal
    effective_total_rate_pct: Decimal


class SimulationCalculateResponseDTO(BaseModel):
    fiscal_year: str
    taxpayer_profile: TaxpayerProfileType
    state_jurisdiction: dict[str, Any]
    autonomous_jurisdiction: dict[str, Any]
    municipality_jurisdiction: dict[str, Any]
    irpf: dict[str, Any]
    social_security: dict[str, Any]
    total_social_security_eur: Decimal
    indirect_taxes: dict[str, Any]
    municipal_taxes: dict[str, Any]
    tier_distribution: TierDistributionDTO
    line_items: list[TaxLineItemDTO]
    tangible_impact: TangibleImpactDTO
