"""REST endpoints for voluntary JWT registration, login and saved simulation history."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db_session
from app.repositories.user_simulation_repository import UserSimulationRepository
from app.schemas.auth import (
    AuthTokenResponseDTO,
    SavedSimulationDTO,
    SaveSimulationRequestDTO,
    UserLoginRequestDTO,
    UserRegisterRequestDTO,
)
from app.services.auth_service import AuthService

router = APIRouter(tags=["Auth & History"])
bearer_scheme = HTTPBearer(auto_error=False)


async def get_current_user_id(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    session: AsyncSession = Depends(get_db_session),
) -> uuid.UUID:
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Autenticación JWT requerida para acceder al historial guardado.",
        )
    auth_service = AuthService(UserSimulationRepository(session))
    try:
        return await auth_service.resolve_user_from_token(credentials.credentials)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token JWT inválido o expirado.",
        ) from exc


@router.post("/auth/register", response_model=AuthTokenResponseDTO, status_code=201)
async def register_user(
    request: UserRegisterRequestDTO,
    session: AsyncSession = Depends(get_db_session),
) -> AuthTokenResponseDTO:
    """Voluntary registration endpoint (GDPR compliant)."""
    service = AuthService(UserSimulationRepository(session))
    try:
        token_data = await service.register(
            email=request.email,
            password=request.password,
            preferred_municipality_code=request.preferred_municipality_code,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return AuthTokenResponseDTO.model_validate(token_data)


@router.post("/auth/login", response_model=AuthTokenResponseDTO)
async def login_user(
    request: UserLoginRequestDTO,
    session: AsyncSession = Depends(get_db_session),
) -> AuthTokenResponseDTO:
    """Authenticate an optional citizen account and return a JWT bearer token."""
    service = AuthService(UserSimulationRepository(session))
    try:
        token_data = await service.login(email=request.email, password=request.password)
    except ValueError as exc:
        raise HTTPException(status_code=401, detail=str(exc)) from exc
    return AuthTokenResponseDTO.model_validate(token_data)


@router.get("/users/me/simulations", response_model=list[SavedSimulationDTO])
async def get_my_simulations(
    user_id: uuid.UUID = Depends(get_current_user_id),
    session: AsyncSession = Depends(get_db_session),
) -> list[SavedSimulationDTO]:
    """List saved simulations for the authenticated citizen."""
    service = AuthService(UserSimulationRepository(session))
    items = await service.list_simulations(user_id)
    return [SavedSimulationDTO.model_validate(item) for item in items]


@router.post("/users/me/simulations", response_model=SavedSimulationDTO, status_code=201)
async def save_my_simulation(
    request: SaveSimulationRequestDTO,
    user_id: uuid.UUID = Depends(get_current_user_id),
    session: AsyncSession = Depends(get_db_session),
) -> SavedSimulationDTO:
    """Persist a simulation snapshot to the user's voluntary history."""
    service = AuthService(UserSimulationRepository(session))
    saved = await service.save_simulation(
        user_id=user_id,
        municipality_code=request.municipality_code,
        fiscal_year=request.fiscal_year,
        taxpayer_profile=request.taxpayer_profile,
        input_payload=request.input_payload,
        result_payload=request.result_payload,
        unlocked_badges=request.unlocked_badges,
    )
    return SavedSimulationDTO.model_validate(saved)
