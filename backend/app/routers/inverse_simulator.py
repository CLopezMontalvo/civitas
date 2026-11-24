"""REST endpoint for the Inverse Simulator ('What if public services did not exist?')."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db_session
from app.repositories.fiscal_repository import FiscalRepository
from app.schemas.inverse_simulator import (
    HealthLifeEpisodeDTO,
    InverseSimulationRequestDTO,
    InverseSimulationResponseDTO,
)
from app.services.inverse_engine import calculate_inverse_comparison

router = APIRouter(prefix="/simulations", tags=["Inverse Simulator"])


@router.get("/health-episodes", response_model=list[HealthLifeEpisodeDTO])
async def get_health_episodes(
    session: AsyncSession = Depends(get_db_session),
) -> list[HealthLifeEpisodeDTO]:
    """Return the catalog of high-impact health life episodes with official GRD costs and citations."""
    fiscal_repo = FiscalRepository(session)
    episodes = await fiscal_repo.get_health_life_episodes()
    return [HealthLifeEpisodeDTO.model_validate(ep) for ep in episodes]


@router.post("/inverse", response_model=InverseSimulationResponseDTO)
async def calculate_inverse_simulation(
    request: InverseSimulationRequestDTO,
    session: AsyncSession = Depends(get_db_session),
) -> InverseSimulationResponseDTO:
    """Compare a household's tax contribution against equivalent private-market prices."""
    fiscal_repo = FiscalRepository(session)
    try:
        context = await fiscal_repo.load_simulation_context(request.municipality_code)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    result = calculate_inverse_comparison(
        total_taxes_paid_eur=request.total_taxes_paid_eur,
        municipality_code=request.municipality_code,
        family_usage=request.family_usage.model_dump(),
        context=context,
    )
    return InverseSimulationResponseDTO.model_validate(result)
