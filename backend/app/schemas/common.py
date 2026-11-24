"""Shared Pydantic v2 schemas for source traceability and institutional governance."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class SourceReferenceDTO(BaseModel):
    """Official citation and URL displayed discreetly inside SourcePopoverComponent."""

    model_config = ConfigDict(from_attributes=True)

    code: str
    title: str
    legal_citation: str
    official_url: str
    publisher: str
    fiscal_year: str
