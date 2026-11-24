"""Pydantic v2 schemas for territorial hierarchy and INE/municipal defaults."""

from __future__ import annotations

from decimal import Decimal
from typing import Literal

from pydantic import BaseModel

from app.schemas.common import SourceReferenceDTO

TaxpayerProfileType = Literal[
    "EMPLOYEE",
    "SELF_EMPLOYED",
    "PENSIONER",
    "STUDENT_UNEMPLOYED",
]


class JurisdictionNodeDTO(BaseModel):
    code: str
    ine_code: str | None = None
    name: str
    level: Literal["STATE", "AUTONOMOUS_COMMUNITY", "MUNICIPALITY"]
    governing_body: str
    fiscal_year: str
    population: int | None = None
    source_reference: SourceReferenceDTO
    children: list[JurisdictionNodeDTO] = []


class IvtmOptionDTO(BaseModel):
    bracket_code: str
    display_label: str
    fixed_annual_quota_eur: Decimal


class ConsumptionDefaultsDTO(BaseModel):
    annual_spend_vat_general_eur: Decimal
    annual_spend_vat_reduced_eur: Decimal
    annual_spend_vat_super_reduced_eur: Decimal
    annual_fuel_liters: Decimal
    fuel_type: Literal["GASOLINE", "DIESEL"] = "GASOLINE"
    annual_electricity_bill_eur: Decimal
    annual_alcohol_tobacco_spend_eur: Decimal
    governing_body: str
    source_reference: SourceReferenceDTO


class MunicipalDefaultsDTO(BaseModel):
    default_cadastral_value_eur: Decimal
    ibi_rate_pct: Decimal
    default_vehicle_cvf_bracket: str
    ivtm_options: list[IvtmOptionDTO]
    governing_body: str
    source_reference: SourceReferenceDTO


class JurisdictionDefaultsResponseDTO(BaseModel):
    municipality_code: str
    autonomous_community_code: str
    taxpayer_profile: TaxpayerProfileType
    fiscal_year: str
    consumption_defaults: ConsumptionDefaultsDTO
    municipal_defaults: MunicipalDefaultsDTO
