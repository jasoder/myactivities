import uuid
from typing import Optional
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
)
from app.core.security_middleware import audit_log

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
