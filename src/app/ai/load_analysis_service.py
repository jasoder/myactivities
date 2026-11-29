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
    daily_tss: Dict[Any, float] = {}

    for act in activities:
        metrics = act.metrics
        dur = (metrics.duration_min if metrics and metrics.duration_min else act.duration_min) or 0
        dist = (metrics.distance_m if metrics and metrics.distance_m else act.distance_m) or 0.0

        # Estimate daily TSS for CTL (42d) / ATL (7d) EWMA across the full 90d window
        if act.actual_date and dur > 0:
            if getattr(act, "intensity", None):
                if_est = max(0.4, min(1.15, float(act.intensity) / 100.0))
            elif metrics and getattr(metrics, "average_hr_bpm", None):
                if_est = max(0.5, min(1.05, float(metrics.average_hr_bpm) / 170.0))
            else:
                if_est = 0.72
            session_tss = (dur / 60.0) * 100.0 * (if_est ** 2)
            act_day = act.actual_date.date()
            daily_tss[act_day] = daily_tss.get(act_day, 0.0) + session_tss

        if act.actual_date and act.actual_date < load_start:
            continue
        total_load_activities += 1

        total_duration_min += dur
        total_distance_m += dist

        sport = act.sport_type or "Other"
        sport_distribution[sport] = sport_distribution.get(sport, 0) + dur

        if act.actual_date:
            days_ago = max(0, (now - act.actual_date).days)
            week_idx = min(days_ago // 7, 3)
            weekly_buckets[week_idx] += dur

    # Compute 42-day CTL and 7-day ATL EWMA up to today + 28d PMC series
    ctl = 0.0
    atl = 0.0
    ewma_days = max(days_back, 90)
    today_date = now.date()
    pmc_series: list[Dict[str, Any]] = []
    for offset in range(ewma_days - 1, -1, -1):
        d = today_date - timedelta(days=offset)
        tss = daily_tss.get(d, 0.0)
        ctl += (tss - ctl) / 42.0
        atl += (tss - atl) / 7.0
        if offset < 28:
            pmc_series.append({
                "date": d.isoformat(),
                "ctl": round(ctl, 1),
                "atl": round(atl, 1),
                "tsb": round(ctl - atl, 1),
            })
    tsb = ctl - atl
    form_status = "Fresh" if tsb > 5 else "Fatigued" if tsb < -10 else "Optimal"

    # Build 8-week Monday-aligned progress series + sport breakdown + milestones
    current_monday = today_date - timedelta(days=today_date.weekday())
    week_starts = [current_monday - timedelta(weeks=w) for w in range(7, -1, -1)]
    week_map: Dict[Any, Dict[str, Any]] = {}
    for ws in week_starts:
        we = ws + timedelta(days=6)
        start_lbl = ws.strftime("%b %d").replace(" 0", " ")
        end_lbl = (
            f"{we.day}"
            if ws.month == we.month
            else we.strftime("%b %d").replace(" 0", " ")
        )
        week_map[ws] = {
            "week_start": ws.isoformat(),
            "label": start_lbl,
            "week_number": ws.isocalendar().week,
            "range_label": f"{start_lbl}–{end_lbl}",
            "hours": 0.0,
            "distance_km": 0.0,
            "sessions": 0,
            "_mins": 0,
            "_dist_m": 0.0,
        }
    sport_agg: Dict[str, Dict[str, Any]] = {}
    longest_session_min = 0
    longest_distance_m = 0.0

    for act in activities:
        metrics = act.metrics
        dur = (metrics.duration_min if metrics and metrics.duration_min else act.duration_min) or 0
        dist = (metrics.distance_m if metrics and metrics.distance_m else act.distance_m) or 0.0
        if dur > longest_session_min:
            longest_session_min = dur
        if dist > longest_distance_m:
            longest_distance_m = dist

        if act.actual_date:
            act_d = act.actual_date.date()
            act_monday = act_d - timedelta(days=act_d.weekday())
            if act_monday in week_map:
                week_map[act_monday]["_mins"] += dur
                week_map[act_monday]["_dist_m"] += dist
                week_map[act_monday]["sessions"] += 1

        if not act.actual_date or act.actual_date >= load_start:
            norm_sport = _normalize_sport_name(act.sport_type)
            if norm_sport.lower() not in {"other", "rest"}:
                entry = sport_agg.setdefault(
                    norm_sport, {"sport": norm_sport, "_mins": 0, "_dist_m": 0.0, "sessions": 0}
                )
                entry["_mins"] += dur
                entry["_dist_m"] += dist
                entry["sessions"] += 1

    weekly_series = [
        {
            "week_start": w["week_start"],
            "label": w["label"],
            "week_number": w["week_number"],
            "range_label": w["range_label"],
            "hours": round(w["_mins"] / 60.0, 2),
            "distance_km": round(w["_dist_m"] / 1000.0, 1),
            "sessions": w["sessions"],
        }
        for w in week_map.values()
    ]
    sport_breakdown = sorted(
        [
            {
                "sport": v["sport"],
                "hours": round(v["_mins"] / 60.0, 1),
                "distance_km": round(v["_dist_m"] / 1000.0, 1),
                "sessions": v["sessions"],
            }
            for v in sport_agg.values()
        ],
        key=lambda x: (x["hours"], x["sessions"]),
        reverse=True,
    )

    active_weeks_streak = 0
    for w in reversed(weekly_series):
        if w["sessions"] > 0:
            active_weeks_streak += 1
        elif w["week_start"] == current_monday.isoformat():
            # Current week still in progress; allow streak from previous week
            continue
        else:
            break

    milestones = {
        "longest_session_min": longest_session_min,
        "longest_distance_km": round(longest_distance_m / 1000.0, 1),
        "active_weeks_streak": active_weeks_streak,
    }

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
        "ctl": round(ctl, 1),
        "atl": round(atl, 1),
        "tsb": round(tsb, 1),
        "form_status": form_status,
        "weekly_series": weekly_series,
        "pmc_series": pmc_series,
        "sport_breakdown": sport_breakdown,
        "milestones": milestones,
    }
