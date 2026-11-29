import uuid
from unittest.mock import AsyncMock, MagicMock, patch
from urllib.parse import quote
import pytest

from conftest import make_mock_athlete, mock_app, mock_obj
from app.main import app


@pytest.mark.asyncio
async def test_unauthenticated_endpoints_rejected():
    """Verify all athlete-scoped activity, AI, and Strava endpoints require JWT auth."""
    fake_id = uuid.uuid4()
    async with mock_app() as client:
        assert (await client.post("/myactivities/activities/", json={"name": "Run"})).status_code == 401
        assert (await client.get(f"/myactivities/activities/detail/{fake_id}")).status_code == 401
        assert (await client.put(f"/myactivities/activities/{fake_id}", json={"name": "X"})).status_code == 401
        assert (await client.delete(f"/myactivities/activities/{fake_id}")).status_code == 401
        assert (await client.get("/myactivities/ai/training-load")).status_code == 401
        assert (await client.post("/myactivities/ai/generate-plan?start_date=2026-03-02T00:00:00Z")).status_code == 401
        assert (await client.post("/myactivities/ai/confirm-plan", json={"workouts": []})).status_code == 401
        assert (await client.get("/myactivities/ai/weekly-recap?week_start=2026-03-02T00:00:00Z")).status_code == 401
        assert (await client.get("/myactivities/strava/auth-url?redirect_uri=http://localhost:5173/strava-callback")).status_code == 401
        assert (await client.post("/myactivities/strava/oauth/callback?code=abc&state=xyz")).status_code == 401
        assert (await client.post("/myactivities/strava/sync")).status_code == 401


@pytest.mark.asyncio
async def test_activity_idor_blocked():
    """Verify an athlete cannot read, update, or delete another athlete's activity."""
    from app.services.auth_service import get_current_athlete

    attacker = make_mock_athlete(athlete_id=uuid.uuid4())
    victim_id = uuid.uuid4()
    act_id = uuid.uuid4()
    victim_activity = mock_obj(id=act_id, athlete_id=victim_id, name="Victim Run")

    async with mock_app() as client:
        app.dependency_overrides[get_current_athlete] = lambda: attacker
        with patch("app.services.activities_service.get_activity_by_id", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = victim_activity
            assert (await client.get(f"/myactivities/activities/detail/{act_id}")).status_code == 404
            assert (await client.put(f"/myactivities/activities/{act_id}", json={"name": "Hacked"})).status_code == 404
            assert (await client.delete(f"/myactivities/activities/{act_id}")).status_code == 404


@pytest.mark.asyncio
async def test_strava_oauth_state_and_redirect_uri_validation():
    """Verify Strava auth-url rejects untrusted redirect_uri and callback rejects forged/cross-user state."""
    from app.services.auth_service import get_current_athlete
    from app.core.security import create_oauth_state_token

    athlete_a = make_mock_athlete(athlete_id=uuid.uuid4())
    other_athlete_state = create_oauth_state_token(str(uuid.uuid4()), "nonce-1")

    async with mock_app() as client:
        app.dependency_overrides[get_current_athlete] = lambda: athlete_a
        with patch.dict("os.environ", {"STRAVA_CLIENT_ID": "12345"}):
            bad_redirect = await client.get(
                f"/myactivities/strava/auth-url?redirect_uri={quote('https://evil.example/cb')}"
            )
            assert bad_redirect.status_code == 400

            good_redirect = await client.get(
                f"/myactivities/strava/auth-url?redirect_uri={quote('http://localhost:5173/strava-callback')}&nonce=abc"
            )
            assert good_redirect.status_code == 200
            assert "state=" in good_redirect.json()["auth_url"]

            root_redirect = await client.get(
                f"/myactivities/strava/auth-url?redirect_uri={quote('http://localhost:5173/')}&nonce=abc"
            )
            assert root_redirect.status_code == 200

        bad_state = await client.post(
            f"/myactivities/strava/oauth/callback?code=abc&state={quote(other_athlete_state)}"
        )
        assert bad_state.status_code == 400


@pytest.mark.asyncio
async def test_token_encryption_ssrf_weak_password_rate_limit_and_headers():
    """Verify Fernet token encryption, SSRF guard, weak password rejection, rate limit, and security headers."""
    from app.core.security import encrypt_secret, decrypt_secret
    from app.core.security_middleware import validate_external_ai_url

    # 1. Token encryption roundtrip + legacy plaintext fallback
    ct = encrypt_secret("strava-secret-token")
    assert ct and ct.startswith("enc::") and "strava-secret-token" not in ct
    assert decrypt_secret(ct) == "strava-secret-token"
    assert decrypt_secret("legacy-plaintext") == "legacy-plaintext"

    # 2. SSRF guard blocks metadata and private non-localhost IPs
    with pytest.raises(ValueError):
        validate_external_ai_url("http://169.254.169.254/latest/meta-data/")
    with pytest.raises(ValueError):
        validate_external_ai_url("https://10.0.0.5/v1")
    assert validate_external_ai_url("https://openrouter.ai/api/v1") == "https://openrouter.ai/api/v1"

    # 3. Weak password rejected + security headers present + rate limiting returns 429
    from app.db.session import get_db

    mock_db = AsyncMock()
    mock_db.execute.return_value = MagicMock(scalar_one_or_none=MagicMock(return_value=None))

    async def override_get_db():
        yield mock_db

    async with mock_app() as client:
        app.dependency_overrides[get_db] = override_get_db
        weak = await client.post(
            "/myactivities/auth/register",
            json={"email": "user@example.com", "password": "aaaaaaaa"},
        )
        assert weak.status_code == 422
        weak_email = await client.post(
            "/myactivities/auth/register",
            json={"email": "runner@example.com", "password": "runner_secret"},
        )
        assert weak_email.status_code == 422
        assert weak.headers.get("x-content-type-options") == "nosniff"
        assert weak.headers.get("x-frame-options") == "DENY"
        assert weak.headers.get("referrer-policy") == "no-referrer"

        for _ in range(10):
            resp = await client.post("/myactivities/auth/login", json={"email": "a@b.com", "password": "wrong"})
            assert resp.status_code == 401
        throttled = await client.post("/myactivities/auth/login", json={"email": "a@b.com", "password": "wrong"})
        assert throttled.status_code == 429


@pytest.mark.asyncio
async def test_upstash_rate_limiter_and_fallback():
    """Verify Upstash Redis REST backend enforcement, 429 Retry-After, x-real-ip, and local fallback."""
    import time
    from starlette.requests import Request
    from app.core.security_middleware import get_client_ip

    scope = {
        "type": "http",
        "headers": [
            (b"x-real-ip", b"203.0.113.5"),
            (b"x-forwarded-for", b"198.51.100.1, 203.0.113.5"),
        ],
    }
    assert get_client_ip(Request(scope)) == "203.0.113.5"

    now_ms = int(time.time() * 1000)
    mock_resp_allow = MagicMock()
    mock_resp_allow.raise_for_status = MagicMock()
    mock_resp_allow.json.return_value = {"result": [1, 1]}

    mock_resp_deny = MagicMock()
    mock_resp_deny.raise_for_status = MagicMock()
    mock_resp_deny.json.return_value = {"result": [0, now_ms - 10_000]}

    import httpx

    orig_post = httpx.AsyncClient.post
    upstash_calls = []
    upstash_behavior = {"response": mock_resp_allow, "error": None}

    async def fake_post(self, url, *args, **kwargs):
        if str(url).startswith("https://demo-redis.upstash.io"):
            upstash_calls.append((str(url), kwargs))
            if upstash_behavior["error"] is not None:
                raise upstash_behavior["error"]
            return upstash_behavior["response"]
        return await orig_post(self, url, *args, **kwargs)

    from app.db.session import get_db

    mock_db = AsyncMock()
    mock_db.execute.return_value = MagicMock(scalar_one_or_none=MagicMock(return_value=None))

    async def override_get_db():
        yield mock_db

    with patch.dict(
        "os.environ",
        {
            "UPSTASH_REDIS_REST_URL": "https://demo-redis.upstash.io",
            "UPSTASH_REDIS_REST_TOKEN": "tok_test",
        },
    ):
        async with mock_app() as client:
            app.dependency_overrides[get_db] = override_get_db
            with patch.object(httpx.AsyncClient, "post", fake_post):
                resp = await client.post("/myactivities/auth/login", json={"email": "a@b.com", "password": "wrong"})
                assert resp.status_code == 401
                assert len(upstash_calls) == 1
                called_url, called_kwargs = upstash_calls[0]
                assert called_url == "https://demo-redis.upstash.io"
                assert called_kwargs["headers"]["Authorization"] == "Bearer tok_test"
                assert called_kwargs["json"][0] == "EVAL"
                assert called_kwargs["json"][3].startswith("rl:auth_login:")

                upstash_behavior["response"] = mock_resp_deny
                throttled = await client.post("/myactivities/auth/login", json={"email": "a@b.com", "password": "wrong"})
                assert throttled.status_code == 429
                assert int(throttled.headers["retry-after"]) >= 1

                # Transport error falls back cleanly to in-memory SlidingWindowRateLimiter
                upstash_behavior["error"] = RuntimeError("network unreachable")
                fallback_resp = await client.post("/myactivities/auth/login", json={"email": "a@b.com", "password": "wrong"})
                assert fallback_resp.status_code == 401


def test_normalize_database_url_neon_params():
    """Verify Neon postgres:// scheme, sslmode, and channel_binding are normalized for asyncpg."""
    from app.db.base import normalize_database_url

    raw = "postgresql://user:p%40ss@ep-cool.eu-central-1.aws.neon.tech/neondb?sslmode=require&channel_binding=require"
    normalized = normalize_database_url(raw)
    assert normalized == "postgresql+asyncpg://user:p%40ss@ep-cool.eu-central-1.aws.neon.tech/neondb?ssl=require"

    local = "postgresql+asyncpg://postgres:pw@localhost:5432/db"
    assert normalize_database_url(local) == local
