import hmac
import logging
import uuid
from typing import Optional
from urllib.parse import quote
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models.athlete import Athlete
from app.schemas.auth import RegisterRequest, LoginRequest
from app.core.security import (
    hash_password,
    verify_password,
    dummy_verify_password,
    create_access_token,
    decode_access_token,
    password_fingerprint,
    create_password_reset_token,
    verify_password_reset_token,
)
from app.core.security_middleware import audit_log
from app.services.email_service import send_password_reset_email

logger = logging.getLogger(__name__)

security_bearer = HTTPBearer(auto_error=False)


async def register_user(db: AsyncSession, register_data: RegisterRequest) -> tuple[Athlete, str]:
    """Register a new user with email and password following OWASP guidelines."""
    normalized_email = register_data.email.strip().lower()

    existing = await db.execute(select(Athlete).where(Athlete.email == normalized_email))
    if existing.scalar_one_or_none():
        audit_log("register_duplicate", email=normalized_email)
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email address already exists.",
        )

    hashed = hash_password(register_data.password)
    athlete = Athlete(
        email=normalized_email,
        name=register_data.name,
        hashed_password=hashed,
        **(
            {"preferred_sports": register_data.preferred_sports}
            if register_data.preferred_sports
            else {}
        ),
    )
    db.add(athlete)
    await db.commit()
    await db.refresh(athlete)

    audit_log("register_success", athlete_id=athlete.id)
    token = create_access_token({"sub": str(athlete.id), "email": athlete.email})
    return athlete, token


async def authenticate_user(db: AsyncSession, login_data: LoginRequest) -> tuple[Athlete, str]:
    """Authenticate a user with email and password with constant-time failure response."""
    normalized_email = login_data.email.strip().lower()
    result = await db.execute(select(Athlete).where(Athlete.email == normalized_email))
    athlete = result.scalar_one_or_none()

    generic_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid email or password.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if not athlete or not athlete.hashed_password:
        dummy_verify_password(login_data.password)
        audit_log("login_failed", email=normalized_email, reason="unknown_or_no_password")
        raise generic_error

    if not verify_password(login_data.password, athlete.hashed_password):
        audit_log("login_failed", athlete_id=athlete.id, reason="bad_password")
        raise generic_error

    audit_log("login_success", athlete_id=athlete.id)
    token = create_access_token({"sub": str(athlete.id), "email": athlete.email})
    return athlete, token


async def get_current_athlete(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security_bearer),
    db: AsyncSession = Depends(get_db),
) -> Athlete:
    """FastAPI dependency to extract and validate the authenticated athlete from the Bearer token."""
    unauthorized = lambda detail: HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=detail,
        headers={"WWW-Authenticate": "Bearer"},
    )

    if not credentials or not credentials.credentials:
        raise unauthorized("Authentication token required.")

    token = credentials.credentials.strip().strip("\"'")
    if token.lower().startswith("bearer "):
        token = token[7:].strip().strip("\"'")

    payload = decode_access_token(token)
    if not payload:
        audit_log("auth_invalid_token")
        raise unauthorized("Invalid or expired authentication token.")

    athlete_id_str = payload.get("sub")
    if not athlete_id_str:
        raise unauthorized("Token missing subject identifier.")

    try:
        athlete_id = uuid.UUID(str(athlete_id_str))
    except ValueError:
        raise unauthorized("Malformed subject identifier in token.")

    result = await db.execute(select(Athlete).where(Athlete.id == athlete_id))
    athlete = result.scalar_one_or_none()
    if not athlete:
        raise unauthorized("Athlete account not found.")
    return athlete


async def request_password_reset(db: AsyncSession, email: str, frontend_origin: str) -> None:
    """Generate and email a short-lived password reset link if an athlete exists (anti-enumeration)."""
    normalized_email = email.strip().lower()
    result = await db.execute(select(Athlete).where(Athlete.email == normalized_email))
    athlete = result.scalar_one_or_none()
    if not athlete:
        audit_log("password_reset_requested_unknown", email=normalized_email)
        return

    reset_token = create_password_reset_token(str(athlete.id), athlete.hashed_password)
    reset_url = f"{frontend_origin.rstrip('/')}/?reset_token={quote(reset_token, safe='')}"
    try:
        await send_password_reset_email(athlete.email, reset_url)
        audit_log("password_reset_sent", athlete_id=athlete.id)
    except Exception as exc:
        logger.warning("Failed to send password reset email for athlete_id=%s: %s", athlete.id, exc)


async def reset_password(db: AsyncSession, token: str, new_password: str) -> None:
    """Verify a single-use password reset token and update the athlete's password."""
    invalid_exc = HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Invalid or expired password reset link.",
    )
    verified = verify_password_reset_token(token)
    if not verified:
        raise invalid_exc

    athlete_id_str, token_fp = verified
    try:
        athlete_id = uuid.UUID(athlete_id_str)
    except ValueError:
        raise invalid_exc

    result = await db.execute(select(Athlete).where(Athlete.id == athlete_id))
    athlete = result.scalar_one_or_none()
    if not athlete or not hmac.compare_digest(password_fingerprint(athlete.hashed_password), token_fp):
        raise invalid_exc

    local_part = str(athlete.email).split("@")[0].strip().lower()
    if len(local_part) >= 4 and local_part in new_password.lower():
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Password cannot contain your email username.",
        )

    athlete.hashed_password = hash_password(new_password)
    await db.commit()
    audit_log("password_reset_success", athlete_id=athlete.id)
