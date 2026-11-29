from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.auth import (
    ForgotPasswordRequest,
    LoginRequest,
    MessageResponse,
    RegisterRequest,
    ResetPasswordRequest,
    TokenResponse,
)
from app.core.security import ACCESS_TOKEN_EXPIRE_SECONDS
from app.core.security_middleware import rate_limit, resolve_frontend_origin
from app.services.auth_service import (
    authenticate_user,
    register_user,
    request_password_reset,
    reset_password,
)

router = APIRouter()


@router.post(
    "/register",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(rate_limit(10, 60, "auth_register"))],
)
async def register_endpoint(
    register_in: RegisterRequest,
    db: AsyncSession = Depends(get_db),
):
    """Register a new athlete with email and password."""
    athlete, token = await register_user(db, register_in)
    return TokenResponse(
        access_token=token,
        token_type="bearer",
        expires_in=ACCESS_TOKEN_EXPIRE_SECONDS,
        athlete=athlete,
    )


@router.post(
    "/login",
    response_model=TokenResponse,
    dependencies=[Depends(rate_limit(10, 60, "auth_login"))],
)
async def login_endpoint(
    login_in: LoginRequest,
    db: AsyncSession = Depends(get_db),
):
    """Authenticate athlete with email and password."""
    athlete, token = await authenticate_user(db, login_in)
    return TokenResponse(
        access_token=token,
        token_type="bearer",
        expires_in=ACCESS_TOKEN_EXPIRE_SECONDS,
        athlete=athlete,
    )


@router.post(
    "/forgot-password",
    response_model=MessageResponse,
    dependencies=[Depends(rate_limit(3, 60, "auth_forgot_password"))],
)
async def forgot_password_endpoint(
    forgot_in: ForgotPasswordRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    """Send a password reset link if an account exists for the provided email."""
    origin = resolve_frontend_origin(request)
    await request_password_reset(db, forgot_in.email, origin)
    return MessageResponse(
        message="If an account with that email exists, a password reset link has been sent."
    )


@router.post(
    "/reset-password",
    response_model=MessageResponse,
    dependencies=[Depends(rate_limit(5, 60, "auth_reset_password"))],
)
async def reset_password_endpoint(
    reset_in: ResetPasswordRequest,
    db: AsyncSession = Depends(get_db),
):
    """Reset athlete password using a valid single-use reset token."""
    await reset_password(db, reset_in.token, reset_in.new_password)
    return MessageResponse(message="Password has been reset successfully.")
