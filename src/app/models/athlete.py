from sqlalchemy import String, Integer, Float, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import JSONB
from datetime import datetime, timezone
from app.db.base import Base
from typing import Optional, TYPE_CHECKING, List
import uuid
from sqlalchemy.dialects.postgresql import UUID

if TYPE_CHECKING:
    from app.models.activities import Activity, WeekPlan, TrainingPreference
    
class Athlete(Base):
    __tablename__ = "athletes"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    email: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    name: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    hashed_password: Mapped[Optional[str]] = mapped_column(String, nullable=True)

    # Performance metrics
    ftp: Mapped[Optional[int]] = mapped_column(Integer)
    threshold_pace: Mapped[Optional[float]] = mapped_column(Float)
    weight: Mapped[Optional[float]] = mapped_column(Float)
    max_hr: Mapped[Optional[int]] = mapped_column(Integer)
    lthr: Mapped[Optional[int]] = mapped_column(Integer)

    # Integrations
    strava_id: Mapped[Optional[str]] = mapped_column(String, unique=True)
    access_token: Mapped[Optional[str]] = mapped_column(String)
    refresh_token: Mapped[Optional[str]] = mapped_column(String)
    token_expires_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    # Preferences
    preferred_sports: Mapped[Optional[list[str]]] = mapped_column(JSONB)
    timezone: Mapped[Optional[str]] = mapped_column(String, default="UTC")
    weekly_training_hours: Mapped[Optional[float]] = mapped_column(Float)
    ai_enabled: Mapped[bool] = mapped_column(default=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        server_default=func.now(),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    @property
    def strava_connected(self) -> bool:
        return bool(self.strava_id or self.access_token)

    # Relationships - New unified Activity model
    activities: Mapped[List["Activity"]] = relationship(
        "Activity", back_populates="athlete", cascade="all, delete-orphan"
    )
    week_plans: Mapped[List["WeekPlan"]] = relationship(
        "WeekPlan", back_populates="athlete", cascade="all, delete-orphan"
    )
    training_preferences: Mapped["TrainingPreference"] = relationship(
        "TrainingPreference", back_populates="athlete", uselist=False, cascade="all, delete-orphan"
    )
