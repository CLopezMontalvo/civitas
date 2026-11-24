"""REST endpoint for empirical and legal tax policy changes (2025/2026)."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db_session
from app.repositories.fiscal_repository import FiscalRepository
from app.schemas.policy_change import TaxPolicyChangeDTO

router = APIRouter(prefix="/policy-changes", tags=["Policy Changes"])


@router.get("", response_model=list[TaxPolicyChangeDTO])
async def list_tax_policy_changes(
    session: AsyncSession = Depends(get_db_session),
) -> list[TaxPolicyChangeDTO]:
    """Return 2025/2026 regulatory tax changes backed by empirical and legal justifications."""
    repo = FiscalRepository(session)
    items = await repo.get_policy_changes()
    return [TaxPolicyChangeDTO.model_validate(item) for item in items]
