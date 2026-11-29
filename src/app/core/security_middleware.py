import ipaddress
import logging
import math
import os
import time
import uuid
from collections import defaultdict, deque
from typing import Deque, Dict
from urllib.parse import urlparse
import httpx
from fastapi import HTTPException, Request, status

audit_logger = logging.getLogger("myactivities.audit")
if not audit_logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s %(message)s"))
    audit_logger.addHandler(handler)
    audit_logger.setLevel(logging.INFO)


def audit_log(event: str, **fields: object) -> None:
    """Emit structured security audit log entry without sensitive credentials."""
    safe_fields = " ".join(f"{k}={v}" for k, v in fields.items() if v is not None)
    audit_logger.info("event=%s %s", event, safe_fields)


class SlidingWindowRateLimiter:
    """In-memory per-IP sliding-window rate limiter."""

    def __init__(self) -> None:
        self._buckets: Dict[str, Deque[float]] = defaultdict(deque)

    def check(self, key: str, max_requests: int, window_seconds: int) -> None:
        now = time.monotonic()
        cutoff = now - window_seconds
        bucket = self._buckets[key]
        while bucket and bucket[0] <= cutoff:
            bucket.popleft()
        if len(bucket) >= max_requests:
            retry_after = max(1, int(window_seconds - (now - bucket[0])))
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Too many requests. Please slow down and try again.",
                headers={"Retry-After": str(retry_after)},
            )
        bucket.append(now)

    def reset(self) -> None:
        self._buckets.clear()


rate_limiter = SlidingWindowRateLimiter()

_SLIDING_WINDOW_LUA = """
redis.call('ZREMRANGEBYSCORE', KEYS[1], '-inf', ARGV[2])
local count = redis.call('ZCARD', KEYS[1])
if count >= tonumber(ARGV[3]) then
  local oldest = redis.call('ZRANGE', KEYS[1], 0, 0, 'WITHSCORES')
  return {0, tonumber(oldest[2] or ARGV[1])}
end
redis.call('ZADD', KEYS[1], ARGV[1], ARGV[5])
redis.call('PEXPIRE', KEYS[1], ARGV[4])
return {1, count + 1}
""".strip()


class UpstashSlidingWindowRateLimiter:
    """Distributed per-IP sliding-window rate limiter backed by Upstash Redis REST."""

    async def check(
        self,
        rest_url: str,
        rest_token: str,
        key: str,
        max_requests: int,
        window_seconds: int,
    ) -> None:
        now_ms = int(time.time() * 1000)
        window_ms = window_seconds * 1000
        cutoff_ms = now_ms - window_ms
        member = f"{now_ms}:{uuid.uuid4().hex[:8]}"
        payload = [
            "EVAL",
            _SLIDING_WINDOW_LUA,
            "1",
            f"rl:{key}",
            str(now_ms),
            str(cutoff_ms),
            str(max_requests),
            str(window_ms),
            member,
        ]
        async with httpx.AsyncClient(timeout=1.5) as client:
            resp = await client.post(
                rest_url.rstrip("/"),
                headers={"Authorization": f"Bearer {rest_token}"},
                json=payload,
            )
            resp.raise_for_status()
            data = resp.json()

        if "error" in data or not isinstance(data.get("result"), list) or not data["result"]:
            raise RuntimeError(f"Unexpected Upstash rate-limit response: {data!r}")

        allowed = int(data["result"][0])
        if allowed == 0:
            oldest_ms = int(data["result"][1]) if len(data["result"]) > 1 else now_ms
            retry_after = max(1, math.ceil((oldest_ms + window_ms - now_ms) / 1000))
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Too many requests. Please slow down and try again.",
                headers={"Retry-After": str(retry_after)},
            )


upstash_rate_limiter = UpstashSlidingWindowRateLimiter()


def get_client_ip(request: Request) -> str:
    real_ip = request.headers.get("x-real-ip")
    if real_ip:
        return real_ip.strip()
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


def rate_limit(max_requests: int, window_seconds: int, scope: str):
    """FastAPI dependency enforcing per-IP sliding-window rate limits (Upstash REST or in-memory)."""
    async def _dependency(request: Request) -> None:
        if os.getenv("DISABLE_RATE_LIMIT") == "1":
            return
        ip = get_client_ip(request)
        key = f"{scope}:{ip}"
        upstash_url = os.getenv("UPSTASH_REDIS_REST_URL", "").strip()
        upstash_token = os.getenv("UPSTASH_REDIS_REST_TOKEN", "").strip()
        if upstash_url and upstash_token:
            try:
                await upstash_rate_limiter.check(upstash_url, upstash_token, key, max_requests, window_seconds)
                return
            except HTTPException:
                raise
            except Exception as exc:
                audit_logger.warning("upstash_rate_limit_fallback scope=%s error=%s", scope, exc)
        rate_limiter.check(key, max_requests, window_seconds)

    return _dependency


def validate_external_ai_url(url: str) -> str:
    """Validate AI_API_URL against SSRF risks (scheme and private/link-local targets)."""
    parsed = urlparse(url)
    is_prod = os.getenv("ENV", "").lower() == "production" or bool(os.getenv("VERCEL"))
    host = (parsed.hostname or "").lower()

    if not host:
        raise ValueError("AI_API_URL must contain a valid hostname.")

    is_local_host = host in {"localhost", "127.0.0.1", "::1"}
    if parsed.scheme != "https":
        if is_prod or not (parsed.scheme == "http" and is_local_host):
            raise ValueError("AI_API_URL must use https:// (http:// only allowed for localhost in dev).")

    try:
        ip = ipaddress.ip_address(host)
        if ip.is_link_local or ip.is_multicast or ip.is_unspecified or (ip.is_private and not is_local_host):
            raise ValueError("AI_API_URL cannot target private or link-local IP ranges.")
    except ValueError as exc:
        if "cannot target" in str(exc):
            raise
        # Hostname (not a raw IP) — block internal metadata domains
        if host.endswith(".internal") or host == "metadata.google.internal":
            raise ValueError("AI_API_URL cannot target internal metadata hostnames.")

    return url


def _get_allowed_origins() -> list[str]:
    origins_env = os.getenv("ALLOWED_ORIGINS", "")
    allowed = [
        o.strip().rstrip("/")
        for o in origins_env.split(",")
        if o.strip() and o.strip() != "*"
    ] or [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]
    for vercel_env in ("VERCEL_PROJECT_PRODUCTION_URL", "VERCEL_URL"):
        host = os.getenv(vercel_env, "").strip().rstrip("/")
        if host:
            vercel_origin = f"https://{host}"
            if vercel_origin not in allowed:
                allowed.append(vercel_origin)
    return allowed


def validate_strava_redirect_uri(redirect_uri: str) -> str:
    """Ensure Strava OAuth redirect_uri matches an explicitly allowed origin/path."""
    parsed = urlparse(redirect_uri)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise HTTPException(status_code=400, detail="Invalid redirect_uri.")

    explicit_env = os.getenv("ALLOWED_STRAVA_REDIRECT_URIS", "")
    allowed = {u.strip() for u in explicit_env.split(",") if u.strip()}
    if not allowed:
        allowed = set()
        for origin in _get_allowed_origins():
            allowed.update({origin, f"{origin}/", f"{origin}/strava-callback"})

    if redirect_uri not in allowed:
        raise HTTPException(status_code=400, detail="Unrecognized redirect_uri.")
    return redirect_uri


def resolve_frontend_origin(request: Request) -> str:
    """Return a trusted frontend base URL for email links without trusting spoofable Host headers."""
    explicit = os.getenv("FRONTEND_URL", "").strip().rstrip("/")
    if explicit:
        return explicit

    allowed = _get_allowed_origins()
    req_origin = (request.headers.get("origin") or "").strip().rstrip("/")
    if req_origin in allowed:
        return req_origin

    for vercel_env in ("VERCEL_PROJECT_PRODUCTION_URL", "VERCEL_URL"):
        host = os.getenv(vercel_env, "").strip().rstrip("/")
        if host:
            return f"https://{host}"

    return allowed[0]
