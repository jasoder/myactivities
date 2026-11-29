"""
Strava sync service - implements Phase 2 requirements.
Syncs Strava activities on app open and upserts into the activities table.
"""

import os
from datetime import datetime, timezone, timedelta
from typing import Optional, Dict, Any

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError
from sqlalchemy import select, func

from app.models.athlete import Athlete
from app.models.activities import Activity, ActivityMetric, ActivityStatus
from app.enums import ActivitySource
from app.integrations.strava.client import StravaClient
from app.core.security import decrypt_secret, encrypt_secret


async def sync_athlete_activities(
    athlete_id: str,
    db: AsyncSession,
    force: bool = False,
    limit: int = 50
) -> Dict[str, int]:
    """
    Sync Strava activities for an athlete.

    This is a key endpoint called by the frontend on calendar mount.
    It fetches activities from Strava and upserts them into the activities table.

    Args:
        athlete_id: UUID of the athlete
        db: Database session
        force: Force full sync (ignore last_synced_at)
        limit: Maximum number of activities to sync

    Returns:
        Dict with counts: {'processed': int, 'new': int, 'skipped': int}
    """
    # Get athlete record
    result = await db.execute(select(Athlete).where(Athlete.id == athlete_id))
    athlete = result.scalar_one_or_none()

    if not athlete:
        raise ValueError(f"Athlete {athlete_id} not found")

    # Check if Strava is connected
    access_token = decrypt_secret(athlete.access_token)
    if not access_token:
        raise ValueError(f"Athlete {athlete_id} has no valid Strava access token")

    # Refresh token if expired
    if athlete.token_expires_at and athlete.token_expires_at <= datetime.now(timezone.utc) + timedelta(minutes=5):
        refresh_token = decrypt_secret(athlete.refresh_token)
        if not refresh_token:
            raise ValueError("Access token expired and no refresh token available")

        token_data = await StravaClient.refresh_access_token(
            refresh_token,
            os.getenv("STRAVA_CLIENT_ID"),
            os.getenv("STRAVA_CLIENT_SECRET")
        )

        access_token = token_data["access_token"]
        new_refresh = token_data.get("refresh_token") or refresh_token
        athlete.access_token = encrypt_secret(access_token)
        athlete.refresh_token = encrypt_secret(new_refresh)
        athlete.token_expires_at = datetime.fromtimestamp(
            token_data["expires_at"], tz=timezone.utc
        )
        await db.commit()

    # Omit `after` on force sync so Strava returns the newest activities first (descending)
    # rather than ascending chronologically from an arbitrary historical timestamp.
    after = None
    if not force:
        after = getattr(athlete, "last_synced_at", None)
        if after is None:
            latest_res = await db.execute(
                select(func.max(Activity.actual_date)).where(
                    Activity.athlete_id == athlete_id,
                    Activity.source == ActivitySource.strava,
                )
            )
            latest_dt = latest_res.scalar_one_or_none()
            if isinstance(latest_dt, datetime):
                after = latest_dt

    # Create Strava client and fetch activities
    strava_client = StravaClient(access_token)

    processed = 0
    new_count = 0
    skipped = 0

    try:
        activities_data = await strava_client.get_activities(
            after=after,
            per_page=min(limit, 100)  # Strava max is 100 per page
        )

        for activity_data in activities_data:
            activity = await _upsert_strava_activity(
                db, athlete_id, activity_data
            )

            if activity:
                new_count += 1
            else:
                skipped += 1
            processed += 1

    finally:
        await strava_client.client.aclose()

    synced_at = datetime.now(timezone.utc)
    if hasattr(athlete, "last_synced_at"):
        athlete.last_synced_at = synced_at
    await db.commit()

    return {
        'processed': processed,
        'new': new_count,
        'skipped': skipped,
        'last_synced_at': synced_at.isoformat()
    }


async def _upsert_strava_activity(
    db: AsyncSession,
    athlete_id: str,
    activity_data: Dict[str, Any]
) -> Optional[Dict[str, Any]]:
    """
    Upsert a Strava activity into the unified activities table.

    Returns the activity data if created, None if skipped (already exists).
    """
    strava_id = str(activity_data.get("id"))

    # Check if already exists (enforced by unique constraint on strava_activity_id)
    existing = await db.execute(
        select(Activity).where(
            Activity.strava_activity_id == strava_id,
            Activity.athlete_id == athlete_id
        )
    )
    if existing.scalar_one_or_none():
        return None

    # Map Strava data to Activity model
    start_date = activity_data.get("start_date_local") or activity_data.get("start_date")
    if isinstance(start_date, str):
        start_date = datetime.fromisoformat(start_date)

    sport_type = _map_strava_sport_type(activity_data.get("type", "").lower())
    distance_m = float(activity_data.get("distance")) if activity_data.get("distance") is not None else None
    moving_time_s = activity_data.get("moving_time") or activity_data.get("elapsed_time")
    duration_min = (moving_time_s // 60) if moving_time_s else None

    # Check if there is a matching planned activity (same athlete, sport_type, date within ±1 day)
    # Pick the closest match by duration_min
    matched_plan = None
    if start_date:
        start_window = start_date - timedelta(days=1)
        end_window = start_date + timedelta(days=1)
        plan_query = await db.execute(
            select(Activity).where(
                Activity.athlete_id == athlete_id,
                Activity.status == ActivityStatus.planned,
                Activity.sport_type == sport_type,
                Activity.planned_date >= start_window,
                Activity.planned_date <= end_window,
            )
        )
        candidates = plan_query.scalars().all()
        if candidates:
            if duration_min is not None:
                # Sort by absolute difference between candidate plan's duration and actual duration
                matched_plan = min(
                    candidates,
                    key=lambda p: abs((p.duration_min or 0) - duration_min),
                )
            else:
                matched_plan = candidates[0]

    try:
        async with db.begin_nested():
            if matched_plan:
                # Update existing planned activity to completed
                activity = matched_plan
                activity.status = ActivityStatus.completed
                activity.actual_date = start_date
                activity.matched_strava_activity_id = strava_id
                activity.strava_activity_id = strava_id
                activity.source = ActivitySource.strava
                activity.last_sync = datetime.now(timezone.utc)
            else:
                # Create new completed Activity (leave external_id=None; Strava upload filenames like
                # "myActivityfile.fit" are not unique, whereas strava_activity_id is unique)
                activity = Activity(
                    athlete_id=athlete_id,
                    strava_activity_id=strava_id,
                    source=ActivitySource.strava,
                    status=ActivityStatus.completed,
                    name=activity_data.get("name"),
                    sport_type=sport_type,
                    description=activity_data.get("description"),
                    duration_min=duration_min,
                    distance_m=distance_m,
                    actual_date=start_date,
                    last_sync=datetime.now(timezone.utc),
                )
                db.add(activity)

            # Attach / update ActivityMetric
            metric = ActivityMetric(
                distance_m=distance_m,
                duration_min=duration_min,
                elevation_gain_m=float(activity_data.get("total_elevation_gain")) if activity_data.get("total_elevation_gain") is not None else None,
                average_speed_mps=float(activity_data.get("average_speed")) if activity_data.get("average_speed") is not None else None,
                average_hr_bpm=float(activity_data.get("average_heartrate")) if activity_data.get("average_heartrate") is not None else None,
                max_hr_bpm=float(activity_data.get("max_heartrate")) if activity_data.get("max_heartrate") is not None else None,
                average_power_w=float(activity_data.get("average_watts")) if activity_data.get("average_watts") is not None else None,
                calories_kcal=float(activity_data.get("calories")) if activity_data.get("calories") is not None else None,
                device_name=activity_data.get("device_name"),
            )
            activity.metrics = metric

            await db.flush()  # Flush inside savepoint so concurrent duplicate inserts roll back safely
    except IntegrityError:
        return None

    return {
        'id': str(activity.id),
        'strava_activity_id': strava_id,
        'name': activity.name,
        'sport_type': activity.sport_type,
    }


def _map_strava_sport_type(strava_type: str) -> str:
    """Map Strava activity types to app sport types."""
    mapping = {
        'run': 'run',
        'ride': 'ride',
        'swim': 'swim',
        'virtual_ride': 'ride',
        'virtualride': 'ride',
        'virtual_run': 'run',
        'virtualrun': 'run',
        'weight_training': 'strength',
        'yoga': 'yoga',
        'strength_training': 'strength',
        'hike': 'hike',
        'walk': 'walk',
        'workout': 'strength',
        'crossfit': 'strength',
        'olympic_lifting': 'strength',
        'row': 'row',
        'kayak': 'water_sports',
        'stand_up_paddling': 'water_sports',
    }
    return mapping.get(strava_type, strava_type.replace('_', ' '))