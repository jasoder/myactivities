import base64
import hashlib
import os
from datetime import datetime, timedelta, timezone
from typing import Any, Optional

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError, VerifyMismatchError
from cryptography.fernet import Fernet, InvalidToken

_ph = PasswordHasher()
_DUMMY_HASH = _ph.hash("dummy_constant_time_password_salt_mitigation")

_DEV_JWT_FALLBACK = "dev-insecure-secret-key-change-in-production-1234567890"
_IS_PRODUCTION = os.getenv("ENV", "").lower() == "production" or bool(os.getenv("VERCEL"))

JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "" if _IS_PRODUCTION else _DEV_JWT_FALLBACK)
if _IS_PRODUCTION and (not JWT_SECRET_KEY or len(JWT_SECRET_KEY) < 32 or JWT_SECRET_KEY == _DEV_JWT_FALLBACK):
    raise RuntimeError("JWT_SECRET_KEY must be configured with at least 32 characters in production.")

_ALLOWED_ALGORITHMS = {"HS256", "HS384", "HS512"}
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
if JWT_ALGORITHM not in _ALLOWED_ALGORITHMS:
    raise ValueError(f"Unsupported JWT_ALGORITHM: {JWT_ALGORITHM}")

ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "720"))
ACCESS_TOKEN_EXPIRE_SECONDS = ACCESS_TOKEN_EXPIRE_MINUTES * 60

_ENC_PREFIX = "enc::"


def _get_fernet() -> Fernet:
    raw_key = os.getenv("TOKEN_ENCRYPTION_KEY", "").strip()
    if raw_key:
        try:
            return Fernet(raw_key.encode("utf-8"))
        except Exception:
            derived = hashlib.sha256(raw_key.encode("utf-8")).digest()
            return Fernet(base64.urlsafe_b64encode(derived))
    derived = hashlib.sha256(f"myactivities-token-enc-v1:{JWT_SECRET_KEY}".encode("utf-8")).digest()
    return Fernet(base64.urlsafe_b64encode(derived))


def encrypt_secret(value: Optional[str]) -> Optional[str]:
    """Encrypt sensitive OAuth tokens at rest using Fernet (AES-128-CBC + HMAC-SHA256)."""
    if not value:
        return value
    if value.startswith(_ENC_PREFIX):
        return value
    token = _get_fernet().encrypt(value.encode("utf-8")).decode("utf-8")
    return f"{_ENC_PREFIX}{token}"


def decrypt_secret(value: Optional[str]) -> Optional[str]:
    """Decrypt encrypted OAuth tokens (falling back gracefully for legacy plaintext values)."""
    if not value:
        return value
    if not value.startswith(_ENC_PREFIX):
        return value
    raw = value[len(_ENC_PREFIX):].encode("utf-8")
    try:
        return _get_fernet().decrypt(raw).decode("utf-8")
    except InvalidToken:
        return None


def hash_password(password: str) -> str:
    """Hash a password using Argon2id with automatic salt generation."""
    return _ph.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plain password against an Argon2id hash."""
    try:
        return _ph.verify(hashed_password, plain_password)
    except (VerifyMismatchError, VerificationError, InvalidHashError):
        return False


def dummy_verify_password(plain_password: str) -> bool:
    """Constant-time password check mitigation for nonexistent user logins."""
    try:
        _ph.verify(_DUMMY_HASH, plain_password)
    except Exception:
        pass
    return False


def create_access_token(data: dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    """Create a signed JWT access token."""
    to_encode = data.copy()
    now = datetime.now(timezone.utc)
    expire = now + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire, "iat": now})
    return jwt.encode(to_encode, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)


def decode_access_token(token: str) -> Optional[dict[str, Any]]:
    """Decode and validate a JWT access token requiring exp, sub, and iat claims."""
    try:
        return jwt.decode(
            token,
            JWT_SECRET_KEY,
            algorithms=[JWT_ALGORITHM],
            options={"require": ["exp", "sub", "iat"]},
        )
    except jwt.PyJWTError:
        return None


def create_oauth_state_token(athlete_id: str, nonce: str) -> str:
    """Create a short-lived signed OAuth state token bound to athlete_id and client nonce."""
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(athlete_id),
        "nonce": nonce,
        "purpose": "strava_oauth_state",
        "iat": now,
        "exp": now + timedelta(minutes=10),
    }
    return jwt.encode(payload, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)


def verify_oauth_state_token(state_token: str, athlete_id: str) -> Optional[str]:
    """Verify signed OAuth state token matches the authenticated athlete; returns nonce if valid."""
    payload = decode_access_token(state_token)
    if not payload:
        return None
    if payload.get("purpose") != "strava_oauth_state":
        return None
    if payload.get("sub") != str(athlete_id):
        return None
    nonce = payload.get("nonce")
    return str(nonce) if nonce else None


def password_fingerprint(hashed_password: Optional[str]) -> str:
    """Short non-reversible fingerprint of the current password hash to make reset tokens single-use."""
    return hashlib.sha256((hashed_password or "").encode("utf-8")).hexdigest()[:16]


def create_password_reset_token(
    athlete_id: str,
    hashed_password: Optional[str],
    expires_minutes: int = 15,
) -> str:
    """Create a short-lived single-use JWT for password recovery."""
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(athlete_id),
        "pwd_fp": password_fingerprint(hashed_password),
        "purpose": "password_reset",
        "iat": now,
        "exp": now + timedelta(minutes=expires_minutes),
    }
    return jwt.encode(payload, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)


def verify_password_reset_token(token: str) -> Optional[tuple[str, str]]:
    """Verify a password reset JWT and return (athlete_id, pwd_fp) if valid."""
    payload = decode_access_token(token)
    if not payload or payload.get("purpose") != "password_reset":
        return None
    sub = payload.get("sub")
    pwd_fp = payload.get("pwd_fp")
    if not sub or not pwd_fp:
        return None
    return str(sub), str(pwd_fp)
