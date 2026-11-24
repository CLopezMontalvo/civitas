"""REST endpoints for territorial hierarchy and INE EPF / municipal defaults."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db_session
from app.repositories.fiscal_repository import FiscalRepository
from app.schemas.jurisdiction import (
    JurisdictionDefaultsResponseDTO,
    JurisdictionNodeDTO,
    TaxpayerProfileType,
)

router = APIRouter(prefix="/jurisdictions", tags=["Jurisdictions"])


@router.get("/tree", response_model=JurisdictionNodeDTO)
async def get_jurisdictions_tree(
    session: AsyncSession = Depends(get_db_session),
) -> JurisdictionNodeDTO:
    """Return State -> Autonomous Community -> Municipality hierarchy with governance metadata."""
    repo = FiscalRepository(session)
    tree = await repo.get_jurisdiction_tree()
    return JurisdictionNodeDTO.model_validate(tree)


@router.get("/{jurisdiction_code}/defaults", response_model=JurisdictionDefaultsResponseDTO)
async def get_jurisdiction_defaults(
    jurisdiction_code: str,
    profile: TaxpayerProfileType = Query(default="EMPLOYEE"),
    session: AsyncSession = Depends(get_db_session),
) -> JurisdictionDefaultsResponseDTO:
    """Return INE EPF statistical consumption baselines and municipal IBI/IVTM defaults."""
    repo = FiscalRepository(session)
    try:
        defaults = await repo.get_defaults(jurisdiction_code, profile)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return JurisdictionDefaultsResponseDTO.model_validate(defaults)
