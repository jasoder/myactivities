from datetime import datetime, timezone, timedelta
from typing import Dict, Any
import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from app.models.activities import Activity, ActivityStatus


_CANONICAL_SPORT_NAMES = {
    "run": "Run",
    "virtualrun": "Run",
    "virtual_run": "Run",
    "ride": "Ride",
    "virtualride": "Ride",
    "virtual_ride": "Ride",
    "cycling": "Ride",
    "swim": "Swim",
    "weighttraining": "WeightTraining",
    "weight_training": "WeightTraining",
    "strength": "WeightTraining",
    "strength_training": "WeightTraining",
    "walk": "Walk",
    "rowing": "Rowing",
    "row": "Rowing",
    "tennis": "Tennis",
    "padel": "Padel",
    "badminton": "Badminton",
    "hike": "Hike",
    "yoga": "Yoga",
}


def _normalize_sport_name(raw: str | None) -> str:
    cleaned = (raw or "").strip()
    if not cleaned:
        return "Other"
    return _CANONICAL_SPORT_NAMES.get(cleaned.lower(), cleaned[:40])


async def calculate_athlete_training_load(
    db: AsyncSession, athlete_id: uuid.UUID, days_back: int = 28
) -> Dict[str, Any]:
    """
    Analyzes completed activities from the past N days (and up to 90 days for recent sports) to calculate:
    - Weekly total duration (hours)
    - Total distance (km)
    - Acute/chronic load metrics & breakdown by sport
    - Recent active sports across the latest 20 completed activities within 90 days
    """
    now = datetime.now(timezone.utc)
    load_start = now - timedelta(days=days_back)
    query_start = now - timedelta(days=max(days_back, 90))

    result = await db.execute(
        select(Activity)
        .where(
            Activity.athlete_id == athlete_id,
            Activity.status == ActivityStatus.completed,
            Activity.actual_date >= query_start,
        )
        .options(selectinload(Activity.metrics))
    )
    activities = list(result.scalars().all())

    total_duration_min = 0
    total_distance_m = 0.0
    total_load_activities = 0
    sport_distribution: Dict[str, int] = {}
    weekly_buckets: Dict[int, float] = {0: 0.0, 1: 0.0, 2: 0.0, 3: 0.0}

    for act in activities:
        if act.actual_date and act.actual_date < load_start:
            continue
        total_load_activities += 1
        metrics = act.metrics
        dur = (metrics.duration_min if metrics and metrics.duration_min else act.duration_min) or 0
        dist = (metrics.distance_m if metrics and metrics.distance_m else act.distance_m) or 0.0

        total_duration_min += dur
        total_distance_m += dist

        sport = act.sport_type or "Other"
        sport_distribution[sport] = sport_distribution.get(sport, 0) + dur

        if act.actual_date:
            days_ago = max(0, (now - act.actual_date).days)
            week_idx = min(days_ago // 7, 3)
            weekly_buckets[week_idx] += dur

    # Inspect latest 20 completed activities (within query_start window) to infer active sports
    sorted_recent = sorted(
        activities,
        key=lambda a: a.actual_date or datetime.min.replace(tzinfo=timezone.utc),
        reverse=True,
    )[:20]
    recent_sport_counts: Dict[str, int] = {}
    for act in sorted_recent:
        norm = _normalize_sport_name(act.sport_type)
        if norm.lower() in {"other", "rest"}:
            continue
        recent_sport_counts[norm] = recent_sport_counts.get(norm, 0) + 1
    recent_sports = [
        s for s, _ in sorted(recent_sport_counts.items(), key=lambda kv: kv[1], reverse=True)
    ]

    avg_weekly_hours = (total_duration_min / 60.0) / (days_back / 7.0) if days_back > 0 else 0.0

    return {
        "athlete_id": str(athlete_id),
        "days_analyzed": days_back,
        "total_activities": total_load_activities,
        "total_duration_hours": round(total_duration_min / 60.0, 2),
        "total_distance_km": round(total_distance_m / 1000.0, 2),
        "average_weekly_hours": round(avg_weekly_hours, 2),
        "weekly_duration_hours": {f"week_{k}_ago": round(v / 60.0, 2) for k, v in weekly_buckets.items()},
        "sport_distribution": sport_distribution,
        "recent_sports": recent_sports,
    }
