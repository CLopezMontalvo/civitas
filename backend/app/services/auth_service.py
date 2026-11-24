"""Voluntary user authentication service (JWT + bcrypt) and saved history management."""

from __future__ import annotations

import uuid
from typing import Any

from app.core.security import create_access_token, decode_access_token, hash_password, verify_password
from app.repositories.user_simulation_repository import UserSimulationRepository


class AuthService:
    """Service layer for voluntary accounts without hindering anonymous simulations."""

    def __init__(self, repo: UserSimulationRepository) -> None:
        self.repo = repo

    async def register(
        self, email: str, password: str, preferred_municipality_code: str | None = None
    ) -> dict[str, str]:
        existing = await self.repo.get_user_by_email(email)
        if existing is not None:
            raise ValueError("El correo electrónico ya está registrado.")
        user = await self.repo.create_user(
            email=email,
            password_hash=hash_password(password),
            preferred_municipality_code=preferred_municipality_code,
        )
        token = create_access_token(subject=str(user.id), extra_claims={"email": user.email})
        return {"access_token": token, "token_type": "bearer", "email": user.email}

    async def login(self, email: str, password: str) -> dict[str, str]:
        user = await self.repo.get_user_by_email(email)
        if user is None or not verify_password(password, user.password_hash):
            raise ValueError("Credenciales inválidas.")
        token = create_access_token(subject=str(user.id), extra_claims={"email": user.email})
        return {"access_token": token, "token_type": "bearer", "email": user.email}

    async def resolve_user_from_token(self, token: str) -> uuid.UUID:
        claims = decode_access_token(token)
        return uuid.UUID(str(claims["sub"]))

    async def save_simulation(
        self,
        user_id: uuid.UUID,
        municipality_code: str,
        fiscal_year: str,
        taxpayer_profile: str,
        input_payload: dict[str, Any],
        result_payload: dict[str, Any],
        unlocked_badges: list[str],
    ) -> dict[str, Any]:
        saved = await self.repo.save_user_simulation(
            user_id=user_id,
            municipality_code=municipality_code,
            fiscal_year=fiscal_year,
            taxpayer_profile=taxpayer_profile,
            input_payload=input_payload,
            result_payload=result_payload,
            unlocked_badges=unlocked_badges,
        )
        return {
            "id": str(saved.id),
            "municipality_id": str(saved.municipality_id),
            "fiscal_year": saved.fiscal_year,
            "taxpayer_profile": saved.taxpayer_profile,
            "input_payload": saved.input_payload,
            "result_payload": saved.result_payload,
            "unlocked_badges": saved.unlocked_badges,
            "created_at": saved.created_at,
        }

    async def list_simulations(self, user_id: uuid.UUID) -> list[dict[str, Any]]:
        rows = await self.repo.list_user_simulations(user_id)
        return [
            {
                "id": str(r.id),
                "municipality_id": str(r.municipality_id),
                "fiscal_year": r.fiscal_year,
                "taxpayer_profile": r.taxpayer_profile,
                "input_payload": r.input_payload,
                "result_payload": r.result_payload,
                "unlocked_badges": r.unlocked_badges,
                "created_at": r.created_at,
            }
            for r in rows
        ]
