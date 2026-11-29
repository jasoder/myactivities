import ipaddress
import logging
import os
import time
from collections import defaultdict, deque
from typing import Deque, Dict
from urllib.parse import urlparse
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


def get_client_ip(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


def rate_limit(max_requests: int, window_seconds: int, scope: str):
    """FastAPI dependency enforcing per-IP sliding-window rate limits."""
    async def _dependency(request: Request) -> None:
        if os.getenv("DISABLE_RATE_LIMIT") == "1":
            return
        ip = get_client_ip(request)
        rate_limiter.check(f"{scope}:{ip}", max_requests, window_seconds)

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


def validate_strava_redirect_uri(redirect_uri: str) -> str:
    """Ensure Strava OAuth redirect_uri matches an explicitly allowed origin/path."""
    parsed = urlparse(redirect_uri)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise HTTPException(status_code=400, detail="Invalid redirect_uri.")

    explicit_env = os.getenv("ALLOWED_STRAVA_REDIRECT_URIS", "")
    allowed = {u.strip() for u in explicit_env.split(",") if u.strip()}
    if not allowed:
        origins_env = os.getenv("ALLOWED_ORIGINS", "")
        origins = [o.strip().rstrip("/") for o in origins_env.split(",") if o.strip()] or [
            "http://localhost:5173",
            "http://127.0.0.1:5173",
            "http://localhost:3000",
            "http://127.0.0.1:3000",
        ]
        allowed = {f"{origin}/strava-callback" for origin in origins}
        for vercel_env in ("VERCEL_URL", "VERCEL_PROJECT_PRODUCTION_URL"):
            host = os.getenv(vercel_env, "").strip().rstrip("/")
            if host:
                allowed.add(f"https://{host}/strava-callback")

    if redirect_uri not in allowed:
        raise HTTPException(status_code=400, detail="Unrecognized redirect_uri.")
    return redirect_uri
