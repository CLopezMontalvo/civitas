"""Pydantic v2 schemas for voluntary JWT user authentication and simulation history."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, EmailStr, Field


class UserRegisterRequestDTO(BaseModel):
    email: EmailStr = Field(..., max_length=255)
    password: str = Field(..., min_length=8, max_length=128)
    preferred_municipality_code: str | None = None


class UserLoginRequestDTO(BaseModel):
    email: EmailStr
    password: str


class AuthTokenResponseDTO(BaseModel):
    access_token: str
    token_type: str = "bearer"
    email: str


class SaveSimulationRequestDTO(BaseModel):
    municipality_code: str
    fiscal_year: str = "2025/2026"
    taxpayer_profile: str
    input_payload: dict[str, Any]
    result_payload: dict[str, Any]
    unlocked_badges: list[str] = []


class SavedSimulationDTO(BaseModel):
    id: str
    municipality_id: str
    fiscal_year: str
    taxpayer_profile: str
    input_payload: dict[str, Any]
    result_payload: dict[str, Any]
    unlocked_badges: list[dict[str, Any]]
    created_at: datetime
