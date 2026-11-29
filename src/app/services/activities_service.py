import uuid
from datetime import datetime
from typing import Optional, List
from sqlalchemy import select, and_, or_
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.activities import Activity, ActivityMetric, ActivityStatus
from app.schemas.activities import (
    ActivitiesEntry,
    ActivitiesSummary,
    ActivityCreate,
    ActivityUpdate,
    ActivityMetricCreate,
)


async def get_activity_by_id(
    db: AsyncSession, activity_id: uuid.UUID
) -> Optional[Activity]:
    result = await db.execute(
        select(Activity)
        .where(Activity.id == activity_id)
        .options(selectinload(Activity.metrics))
    )
    return result.scalar_one_or_none()


async def get_activities_by_date_range(
    db: AsyncSession, athlete_id: uuid.UUID, start_date: datetime, end_date: datetime
) -> List[Activity]:
    """Query activities where planned_date or actual_date falls within [start_date, end_date]."""
    result = await db.execute(
        select(Activity)
        .where(
            Activity.athlete_id == athlete_id,
            or_(
                and_(
                    Activity.planned_date.isnot(None),
                    Activity.planned_date >= start_date,
                    Activity.planned_date <= end_date,
                ),
                and_(
                    Activity.actual_date.isnot(None),
                    Activity.actual_date >= start_date,
                    Activity.actual_date <= end_date,
                ),
            ),
        )
        .options(selectinload(Activity.metrics))
    )
    return list(result.scalars().all())


async def create_activity(
    db: AsyncSession,
    activity_in: ActivityCreate,
    metrics_in: Optional[ActivityMetricCreate] = None,
) -> Activity:
    new_activity = Activity(**activity_in.model_dump())
    if metrics_in and new_activity.status == ActivityStatus.completed:
        new_activity.metrics = ActivityMetric(**metrics_in.model_dump())
    db.add(new_activity)
    await db.commit()
    loaded = await get_activity_by_id(db, new_activity.id)
    return loaded or new_activity


async def update_activity(
    db: AsyncSession,
    db_activity: Activity,
    activity_in: ActivityUpdate,
) -> Activity:
    update_data = activity_in.model_dump(exclude_unset=True)

    if db_activity.status == ActivityStatus.completed and "status" not in update_data:
        db_activity.status = ActivityStatus.modified

    for field, value in update_data.items():
        setattr(db_activity, field, value)

    await db.commit()
    loaded = await get_activity_by_id(db, db_activity.id)
    return loaded or db_activity


async def delete_activity(db: AsyncSession, activity: Activity) -> None:
    await db.delete(activity)
    await db.commit()


async def get_activities_events(
    db: AsyncSession, athlete_id: uuid.UUID, start_date: datetime, end_date: datetime
) -> List[ActivitiesEntry]:
    activities = await get_activities_by_date_range(db, athlete_id, start_date, end_date)
    events: List[ActivitiesEntry] = []

    for a in activities:
        date_val = (
            (a.actual_date or a.planned_date)
            if a.status == ActivityStatus.completed
            else (a.planned_date or a.actual_date)
        )
        if not date_val:
            continue

        metrics = a.metrics
        distance = (
            metrics.distance_m
            if (metrics and metrics.distance_m is not None)
            else a.distance_m
        )
        duration_min = (
            metrics.duration_min
            if (metrics and metrics.duration_min is not None)
            else a.duration_min
        )

        events.append(
            ActivitiesEntry(
                id=a.id,
                date=date_val,
                title=a.name or "Untitled Activity",
                type=a.sport_type or "Other",
                status=a.status.value,
                data=ActivitiesSummary(
                    distance_m=distance,
                    duration_s=duration_min * 60 if duration_min is not None else None,
                    training_load=a.intensity,
                ),
            )
        )

    events.sort(key=lambda x: x.date)
    return events
