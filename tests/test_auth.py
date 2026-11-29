import pytest
import uuid
from unittest.mock import AsyncMock, patch, MagicMock

from conftest import mock_app, make_mock_athlete
from app.main import app
from app.core.security import (
    hash_password,
    verify_password,
    dummy_verify_password,
    create_access_token,
    decode_access_token,
)


# 1. Security Unit Tests
def test_argon2_hashing_and_verification():
    raw = "MySecurePassword123!"
    hashed = hash_password(raw)
    assert hashed != raw
    assert hashed.startswith("$argon2")
    assert verify_password(raw, hashed) is True
    assert verify_password("WrongPassword", hashed) is False


def test_dummy_verify_password():
    assert dummy_verify_password("some_random_password") is False


def test_jwt_create_and_decode():
    sub = str(uuid.uuid4())
    token = create_access_token({"sub": sub, "email": "test@example.com"})
    payload = decode_access_token(token)
    assert payload is not None
    assert payload["sub"] == sub
    assert payload["email"] == "test@example.com"
    assert "exp" in payload


def test_jwt_decode_invalid():
    assert decode_access_token("invalid.token.here") is None


# 2. Auth Endpoint Tests
@pytest.mark.asyncio
async def test_register_success():
    async with mock_app() as client:
        with patch("app.api.routers.auth.register_user", new_callable=AsyncMock) as mock_reg:
            test_id = uuid.uuid4()
            mock_athlete = make_mock_athlete(athlete_id=test_id, email="runner@example.com")
            mock_reg.return_value = (mock_athlete, "mock_jwt_token")

            res = await client.post(
                "/myactivities/auth/register",
                json={"email": "runner@example.com", "password": "Password123!", "name": "Runner"},
            )
            assert res.status_code == 201
            data = res.json()
            assert data["access_token"] == "mock_jwt_token"
            assert data["token_type"] == "bearer"
            assert data["expires_in"] > 0
            assert data["athlete"]["email"] == "runner@example.com"
            assert "access_token" not in data["athlete"]
            assert "refresh_token" not in data["athlete"]
            assert "hashed_password" not in data["athlete"]
            assert "strava_connected" in data["athlete"]


@pytest.mark.asyncio
async def test_register_password_too_short():
    async with mock_app() as client:
        res = await client.post(
            "/myactivities/auth/register",
            json={"email": "runner@example.com", "password": "short"},
        )
        assert res.status_code == 422


@pytest.mark.asyncio
async def test_login_success():
    async with mock_app() as client:
        with patch("app.api.routers.auth.authenticate_user", new_callable=AsyncMock) as mock_auth:
            test_id = uuid.uuid4()
            mock_athlete = make_mock_athlete(athlete_id=test_id, email="runner@example.com")
            mock_auth.return_value = (mock_athlete, "valid_token_xyz")

            res = await client.post(
                "/myactivities/auth/login",
                json={"email": "runner@example.com", "password": "Password123!"},
            )
            assert res.status_code == 200
            data = res.json()
            assert data["access_token"] == "valid_token_xyz"
            assert data["token_type"] == "bearer"
            assert data["expires_in"] > 0
            assert data["athlete"]["email"] == "runner@example.com"
            assert "access_token" not in data["athlete"]
            assert "refresh_token" not in data["athlete"]
            assert "hashed_password" not in data["athlete"]


@pytest.mark.asyncio
async def test_get_me_without_token():
    async with mock_app() as client:
        res = await client.get("/myactivities/user")
        assert res.status_code == 401


@pytest.mark.asyncio
async def test_get_me_with_valid_token():
    from app.services.auth_service import get_current_athlete

    test_id = uuid.uuid4()
    mock_athlete = make_mock_athlete(athlete_id=test_id, email="athlete@example.com")

    async def mock_get_current_athlete():
        return mock_athlete

    async with mock_app() as client:
        app.dependency_overrides[get_current_athlete] = mock_get_current_athlete
        try:
            res = await client.get(
                "/myactivities/user",
                headers={"Authorization": "Bearer mock_token"},
            )
            assert res.status_code == 200
            assert res.json()["email"] == "athlete@example.com"
        finally:
            app.dependency_overrides.pop(get_current_athlete, None)



@pytest.mark.asyncio
async def test_get_current_athlete_real_token_variations():
    from app.services.auth_service import get_current_athlete
    from fastapi.security import HTTPAuthorizationCredentials

    test_id = uuid.uuid4()
    token = create_access_token({"sub": str(test_id), "email": "athlete@example.com"})
    mock_athlete = make_mock_athlete(athlete_id=test_id, email="athlete@example.com")

    mock_db = AsyncMock()
    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = mock_athlete
    mock_db.execute.return_value = mock_result

    # 1. Normal clean token
    creds = HTTPAuthorizationCredentials(scheme="Bearer", credentials=token)
    user = await get_current_athlete(creds, mock_db)
    assert user.id == test_id

    # 2. Token with accidental redundant 'Bearer ' prefix (from Swagger UI paste)
    creds_double = HTTPAuthorizationCredentials(scheme="Bearer", credentials=f"Bearer {token}")
    user_double = await get_current_athlete(creds_double, mock_db)
    assert user_double.id == test_id

    # 3. Token with surrounding quotes (from JSON copy paste)
    creds_quotes = HTTPAuthorizationCredentials(scheme="Bearer", credentials=f'"{token}"')
    user_quotes = await get_current_athlete(creds_quotes, mock_db)
    assert user_quotes.id == test_id


# 3. Service Level Auth Tests
@pytest.mark.asyncio
async def test_service_register_duplicate_email():
    from app.services.auth_service import register_user
    from app.schemas.auth import RegisterRequest
    from fastapi import HTTPException

    mock_db = AsyncMock()
    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = make_mock_athlete()
    mock_db.execute.return_value = mock_result

    with pytest.raises(HTTPException) as exc_info:
        await register_user(mock_db, RegisterRequest(email="dup@example.com", password="Password123!"))
    assert exc_info.value.status_code == 409


@pytest.mark.asyncio
async def test_service_authenticate_bad_password():
    from app.services.auth_service import authenticate_user
    from app.schemas.auth import LoginRequest
    from fastapi import HTTPException

    mock_db = AsyncMock()
    mock_result = MagicMock()
    hashed = hash_password("CorrectPassword123!")
    mock_result.scalar_one_or_none.return_value = make_mock_athlete(hashed_pwd=hashed)
    mock_db.execute.return_value = mock_result

    with pytest.raises(HTTPException) as exc_info:
        await authenticate_user(mock_db, LoginRequest(email="user@example.com", password="WrongPassword!"))
    assert exc_info.value.status_code == 401
    assert "Invalid email or password" in exc_info.value.detail


@pytest.mark.asyncio
async def test_service_authenticate_nonexistent_user_calls_dummy():
    from app.services.auth_service import authenticate_user
    from app.schemas.auth import LoginRequest
    from fastapi import HTTPException

    mock_db = AsyncMock()
    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = None
    mock_db.execute.return_value = mock_result

    with patch("app.services.auth_service.dummy_verify_password") as mock_dummy:
        with pytest.raises(HTTPException) as exc_info:
            await authenticate_user(mock_db, LoginRequest(email="unknown@example.com", password="Password123!"))
        assert exc_info.value.status_code == 401
        assert mock_dummy.called


@pytest.mark.asyncio
async def test_register_request_preferred_sports_sanitized():
    from app.schemas.auth import RegisterRequest

    req = RegisterRequest(
        email="padel@example.com",
        password="StrongPass!987",
        name="Padel Player",
        preferred_sports=[" Run ", "Padel", "Run", ""],
    )
    assert req.preferred_sports == ["Run", "Padel"]


@pytest.mark.asyncio
async def test_forgot_and_reset_password_flow():
    """Verify forgot-password anti-enumeration, trusted origin, Brevo send, and single-use reset."""
    from app.db.session import get_db

    athlete = make_mock_athlete(
        email="athlete@example.com",
        hashed_pwd=hash_password("OldPassword123!"),
    )
    mock_db = AsyncMock()

    async def override_get_db():
        yield mock_db

    sent_payloads = []

    async def fake_send_email(to_email: str, reset_url: str):
        sent_payloads.append((to_email, reset_url))

    async with mock_app() as client:
        app.dependency_overrides[get_db] = override_get_db
        with patch("app.services.auth_service.send_password_reset_email", side_effect=fake_send_email):
            # Unknown email still returns 200 and sends nothing
            mock_db.execute.return_value = MagicMock(scalar_one_or_none=MagicMock(return_value=None))
            unknown_resp = await client.post(
                "/myactivities/auth/forgot-password",
                json={"email": "missing@example.com"},
            )
            assert unknown_resp.status_code == 200
            assert sent_payloads == []

            # Known email ignores untrusted Origin header and sends signed reset token
            mock_db.execute.return_value = MagicMock(scalar_one_or_none=MagicMock(return_value=athlete))
            known_resp = await client.post(
                "/myactivities/auth/forgot-password",
                json={"email": "athlete@example.com"},
                headers={"Origin": "https://evil.example.com"},
            )
            assert known_resp.status_code == 200
            assert len(sent_payloads) == 1
            to_email, reset_url = sent_payloads[0]
            assert to_email == "athlete@example.com"
            assert not reset_url.startswith("https://evil.example.com")
            assert "?reset_token=" in reset_url

            token = reset_url.split("?reset_token=", 1)[1]

            # Valid reset updates password hash
            reset_resp = await client.post(
                "/myactivities/auth/reset-password",
                json={"token": token, "new_password": "NewStrongPassword!99"},
            )
            assert reset_resp.status_code == 200
            assert verify_password("NewStrongPassword!99", athlete.hashed_password)

            # Reusing the same token fails because password fingerprint changed
            reuse_resp = await client.post(
                "/myactivities/auth/reset-password",
                json={"token": token, "new_password": "AnotherPassword!99"},
            )
            assert reuse_resp.status_code == 400

