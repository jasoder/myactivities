import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models.athlete import Athlete
from app.services.auth_service import get_current_athlete
from app.core.security_middleware import audit_log
from app.schemas.activities import ActivityCreate, ActivityUpdate, ActivityRead
from app.services import activities_service

router = APIRouter()


async def _get_owned_activity_or_404(
    db: AsyncSession, activity_id: uuid.UUID, current_athlete: Athlete
):
    activity = await activities_service.get_activity_by_id(db, activity_id)
    if not activity or activity.athlete_id != current_athlete.id:
        if activity:
            audit_log("activity_idor_blocked", actor_id=current_athlete.id, activity_id=activity_id)
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Activity not found")
    return activity


@router.post("/", response_model=ActivityRead, status_code=status.HTTP_201_CREATED)
async def create_activity_endpoint(
    activity_in: ActivityCreate,
    current_athlete: Athlete = Depends(get_current_athlete),
    db: AsyncSession = Depends(get_db),
):
    """Create a new planned or completed activity for the authenticated athlete."""
    activity_in.athlete_id = current_athlete.id
    return await activities_service.create_activity(db, activity_in)


@router.get("/detail/{activity_id}", response_model=ActivityRead)
async def get_activity_detail_endpoint(
    activity_id: uuid.UUID,
    current_athlete: Athlete = Depends(get_current_athlete),
    db: AsyncSession = Depends(get_db),
):
    return await _get_owned_activity_or_404(db, activity_id, current_athlete)


@router.put("/{activity_id}", response_model=ActivityRead)
async def update_activity_endpoint(
    activity_id: uuid.UUID,
    activity_in: ActivityUpdate,
    current_athlete: Athlete = Depends(get_current_athlete),
    db: AsyncSession = Depends(get_db),
):
    db_activity = await _get_owned_activity_or_404(db, activity_id, current_athlete)
    return await activities_service.update_activity(db, db_activity, activity_in)


@router.delete("/{activity_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_activity_endpoint(
    activity_id: uuid.UUID,
    current_athlete: Athlete = Depends(get_current_athlete),
    db: AsyncSession = Depends(get_db),
):
    db_activity = await _get_owned_activity_or_404(db, activity_id, current_athlete)
    await activities_service.delete_activity(db, db_activity)
    return None
