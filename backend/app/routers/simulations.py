"""REST endpoint for multi-level Spanish tax simulation and tangible impact calculation."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db_session
from app.repositories.fiscal_repository import FiscalRepository
from app.repositories.user_simulation_repository import UserSimulationRepository
from app.schemas.simulation import (
    SimulationCalculateRequestDTO,
    SimulationCalculateResponseDTO,
)
from app.services.impact_engine import build_tangible_impact
from app.services.tax_engine.orchestrator import run_full_tax_simulation

router = APIRouter(prefix="/simulations", tags=["Simulations"])


@router.post("/calculate", response_model=SimulationCalculateResponseDTO)
async def calculate_simulation(
    request: SimulationCalculateRequestDTO,
    session: AsyncSession = Depends(get_db_session),
) -> SimulationCalculateResponseDTO:
    """Execute full multi-tier tax simulation, COFOG breakdown, tangible units and civic badges."""
    fiscal_repo = FiscalRepository(session)
    try:
        context = await fiscal_repo.load_simulation_context(request.municipality_code)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    payload_dict = request.model_dump()
    tax_result = run_full_tax_simulation(payload_dict, context)
    tangible_impact = build_tangible_impact(tax_result, context)
    tax_result["tangible_impact"] = tangible_impact

    # Record PII-free aggregated statistical metric
    metrics_repo = UserSimulationRepository(session)
    await metrics_repo.record_anonymous_metric(
        municipality_code=request.municipality_code,
        fiscal_year=tax_result["fiscal_year"],
        taxpayer_profile=request.taxpayer_profile,
        gross_annual_income=request.gross_annual_income_eur,
        total_taxes_eur=tax_result["tier_distribution"]["total_taxes_eur"],
        effective_rate_pct=tax_result["tier_distribution"]["effective_total_rate_pct"],
    )

    return SimulationCalculateResponseDTO.model_validate(tax_result)
