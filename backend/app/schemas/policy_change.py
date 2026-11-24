"""Pydantic v2 schemas for empirical tax policy changes and budget overviews."""

from __future__ import annotations

from decimal import Decimal
from typing import Any

from pydantic import BaseModel

from app.schemas.common import SourceReferenceDTO


class TaxPolicyChangeDTO(BaseModel):
    code: str
    title: str
    affected_tax: str
    legal_instrument: str
    change_description: str
    empirical_justification: str
    impact_category: str
    governing_body: str
    fiscal_year: str
    source_reference: SourceReferenceDTO


class BudgetAllocationOverviewDTO(BaseModel):
    cofog_code: str
    category_name: str
    share_pct: Decimal
    description: str
    governing_body: str
    fiscal_year: str
    source_reference: SourceReferenceDTO


class BudgetOverviewResponseDTO(BaseModel):
    jurisdiction: dict[str, Any]
    allocations: list[BudgetAllocationOverviewDTO]
    unit_costs: list[dict[str, Any]]
