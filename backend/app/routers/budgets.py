"""REST endpoint for COFOG functional budgets and unit costs by jurisdiction."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db_session
from app.repositories.fiscal_repository import FiscalRepository
from app.schemas.policy_change import BudgetOverviewResponseDTO

router = APIRouter(prefix="/budgets", tags=["Budgets"])


@router.get("/{jurisdiction_code}", response_model=BudgetOverviewResponseDTO)
async def get_jurisdiction_budget(
    jurisdiction_code: str,
    session: AsyncSession = Depends(get_db_session),
) -> BudgetOverviewResponseDTO:
    """Return COFOG budget distribution and service unit costs for a jurisdiction."""
    repo = FiscalRepository(session)
    try:
        overview = await repo.get_budget_overview(jurisdiction_code)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return BudgetOverviewResponseDTO.model_validate(overview)
