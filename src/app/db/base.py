import os
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.pool import NullPool


def normalize_database_url(raw_url: str) -> str:
    """Normalize Postgres connection URLs (including Neon libpq query params) for asyncpg."""
    if raw_url.startswith("postgres://"):
        raw_url = raw_url.replace("postgres://", "postgresql+asyncpg://", 1)
    elif raw_url.startswith("postgresql://"):
        raw_url = raw_url.replace("postgresql://", "postgresql+asyncpg://", 1)

    url = make_url(raw_url)
    if not url.drivername.startswith("postgresql"):
        return raw_url

    query = dict(url.query)
    changed = False
    if "channel_binding" in query:
        query.pop("channel_binding")
        changed = True
    if "sslmode" in query:
        sslmode = query.pop("sslmode")
        if sslmode and "ssl" not in query:
            query["ssl"] = sslmode
        changed = True

    return url.set(query=query).render_as_string(hide_password=False) if changed else raw_url


DATABASE_URL = normalize_database_url(
    os.environ.get(
        "DATABASE_URL",
        "postgresql+asyncpg://postgres:myactivities@db:5432/myactivities-test",
    )
)

DB_ECHO = os.getenv("DB_ECHO", "false").lower() == "true"
USE_NULL_POOL = os.getenv("DB_POOL_MODE", "").lower() == "null" or bool(os.getenv("VERCEL"))


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy models."""


engine_kwargs = {"echo": DB_ECHO}
if USE_NULL_POOL:
    engine_kwargs["poolclass"] = NullPool
else:
    engine_kwargs["pool_pre_ping"] = True

engine = create_async_engine(DATABASE_URL, **engine_kwargs)
async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
