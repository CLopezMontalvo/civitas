"""CIVITAS FastAPI application entrypoint."""

from __future__ import annotations

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.database import get_db_session
from app.routers import (
    auth,
    budgets,
    inverse_simulator,
    jurisdictions,
    policy_changes,
    simulations,
)

settings = get_settings()

app = FastAPI(
    title="CIVITAS — Plataforma de Gamificación y Transparencia Fiscal (España 2025/2026)",
    version="1.0.0",
    description=(
        "Motor jurídico-tributario multinivel (Estado, CCAA y Municipios) con trazabilidad "
        "normativa oficial, impacto tangible COFOG y simulador inverso."
    ),
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

API_V1_PREFIX = "/api/v1"
app.include_router(jurisdictions.router, prefix=API_V1_PREFIX)
app.include_router(simulations.router, prefix=API_V1_PREFIX)
app.include_router(inverse_simulator.router, prefix=API_V1_PREFIX)
app.include_router(policy_changes.router, prefix=API_V1_PREFIX)
app.include_router(budgets.router, prefix=API_V1_PREFIX)
app.include_router(auth.router, prefix=API_V1_PREFIX)


@app.get("/health", tags=["Health"])
async def health_check(session: AsyncSession = Depends(get_db_session)) -> dict[str, str]:
    """Readiness/liveness check validating PostgreSQL 16 connectivity."""
    try:
        await session.execute(text("SELECT 1"))
        db_status = "connected"
    except Exception as exc:
        if not settings.use_catalog_fallback:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Database unavailable",
            ) from exc
        db_status = "catalog_fallback"

    return {
        "status": "ok",
        "database": db_status,
        "fiscal_year": settings.fiscal_year,
    }
