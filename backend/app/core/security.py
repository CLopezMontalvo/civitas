"""Password hashing and JWT token handling for optional user accounts."""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import secrets
from datetime import UTC, datetime, timedelta
from typing import Any

from app.core.config import get_settings

try:
    from passlib.context import CryptContext

    _pwd_context: CryptContext | None = CryptContext(schemes=["bcrypt"], deprecated="auto")
except ImportError:
    _pwd_context = None

try:
    import jwt as pyjwt
except ImportError:
    pyjwt = None  # type: ignore[assignment]


def hash_password(password: str) -> str:
    """Hash a plaintext password using bcrypt (or PBKDF2-SHA256 fallback in minimal envs)."""
    if _pwd_context is not None:
        return _pwd_context.hash(password)
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 200_000).hex()
    return f"pbkdf2_sha256${salt}${digest}"


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plaintext password against a stored password hash."""
    if hashed_password.startswith("pbkdf2_sha256$"):
        _, salt, expected = hashed_password.split("$", 2)
        computed = hashlib.pbkdf2_hmac(
            "sha256", plain_password.encode("utf-8"), salt.encode("utf-8"), 200_000
        ).hex()
        return hmac.compare_digest(computed, expected)
    if _pwd_context is not None:
        return _pwd_context.verify(plain_password, hashed_password)
    return False


def create_access_token(subject: str, extra_claims: dict[str, Any] | None = None) -> str:
    """Create a signed JWT access token."""
    settings = get_settings()
    now = datetime.now(UTC)
    expire = now + timedelta(minutes=settings.access_token_expire_minutes)
    payload: dict[str, Any] = {
        "sub": subject,
        "iat": int(now.timestamp()),
        "exp": int(expire.timestamp()),
    }
    if extra_claims:
        payload.update(extra_claims)

    if pyjwt is not None:
        return str(pyjwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm))

    header = base64.urlsafe_b64encode(json.dumps({"alg": "HS256", "typ": "JWT"}).encode()).rstrip(b"=").decode()
    body = base64.urlsafe_b64encode(json.dumps(payload).encode()).rstrip(b"=").decode()
    signing_input = f"{header}.{body}".encode("utf-8")
    sig = hmac.new(settings.jwt_secret_key.encode("utf-8"), signing_input, hashlib.sha256).digest()
    encoded_sig = base64.urlsafe_b64encode(sig).rstrip(b"=").decode()
    return f"{header}.{body}.{encoded_sig}"


def decode_access_token(token: str) -> dict[str, Any]:
    """Decode and validate a JWT access token."""
    settings = get_settings()
    if pyjwt is not None:
        return dict(pyjwt.decode(token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm]))

    parts = token.split(".")
    if len(parts) != 3:
        raise ValueError("Invalid token structure")
    header_b64, body_b64, sig_b64 = parts
    signing_input = f"{header_b64}.{body_b64}".encode("utf-8")
    expected_sig = hmac.new(settings.jwt_secret_key.encode("utf-8"), signing_input, hashlib.sha256).digest()
    actual_sig = base64.urlsafe_b64decode(sig_b64 + "=" * (-len(sig_b64) % 4))
    if not hmac.compare_digest(expected_sig, actual_sig):
        raise ValueError("Invalid token signature")
    payload = json.loads(base64.urlsafe_b64decode(body_b64 + "=" * (-len(body_b64) % 4)).decode("utf-8"))
    if int(datetime.now(UTC).timestamp()) > int(payload.get("exp", 0)):
        raise ValueError("Token expired")
    return dict(payload)
