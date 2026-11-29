from datetime import datetime, timezone, timedelta
from typing import Dict, Any, List, Optional
import asyncio
import uuid
import json
import re
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from sqlalchemy.orm import selectinload

from app.models.athlete import Athlete
from app.models.activities import Activity, ActivityMetric, WeekPlan, TrainingPreference, ActivityStatus
from app.enums import ActivitySource
from app.ai.client import AIClient
from app.ai.load_analysis_service import calculate_athlete_training_load
from app.services import athlete_service, activities_service


def _normalize_plan_metadata(
    item: Dict[str, Any],
    duration_val: int,
    intensity_val: Any,
    sport_val: str,
) -> Dict[str, Any]:
    """Ensure plan_metadata matches the UI structure whether LLM returns compact or nested fields."""
    existing = item.get("plan_metadata")
    if isinstance(existing, dict) and existing:
        return existing

    note = item.get("note") or item.get("reasoning") or ""
    if sport_val == "Other" or not duration_val:
        return {
            "structure": {"rest": True},
            "target_duration_min": 0,
            "reasoning": note or "Rest & recovery",
        }

    warmup_desc = item.get("warmup") or "Easy warm-up"
    main_desc = item.get("main") or item.get("name") or "Main training set"
    cooldown_desc = item.get("cooldown") or "Easy cool-down"

    warmup_min = min(10, max(5, duration_val // 6))
    cooldown_min = min(10, max(5, duration_val // 8))
    main_min = max(5, duration_val - warmup_min - cooldown_min)

    intervals = 1
    set_dur = main_min
    iv_match = re.search(r"(\d+)\s*[xX×]\s*(\d+)\s*m", str(main_desc))
    if iv_match:
        intervals = max(1, int(iv_match.group(1)))
        set_dur = max(1, int(iv_match.group(2)))

    return {
        "structure": {
            "warmup": {"duration_min": warmup_min, "description": warmup_desc},
            "main_set": [{
                "intervals": intervals,
                "duration_min": set_dur,
                "intensity": main_desc,
                "recovery_min": 2 if intervals > 1 else 0,
            }],
            "cooldown": {"duration_min": cooldown_min, "description": cooldown_desc},
        },
        "target_duration_min": duration_val,
        "target_intensity": intensity_val,
        "reasoning": note or "Targeted training stimulus",
    }


def _has_sport_clump(workouts: List[Dict[str, Any]], threshold: int = 3) -> bool:
    """Return True if threshold+ consecutive active workouts share the same sport_type."""
    streak = 0
    prev_sport = None
    for w in sorted(workouts, key=lambda x: x.get("day_offset", 0)):
        if (w.get("duration_min") or 0) <= 0 or w.get("sport_type") == "Other":
            continue
        sport = w.get("sport_type")
        streak = streak + 1 if sport == prev_sport else 1
        prev_sport = sport
        if streak >= threshold:
            return True
    return False


def _interleave_clumped_workouts(workouts: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Redistribute active workouts across active day slots to avoid 3+ consecutive same-sport days."""
    active_indices = [
        i for i, w in enumerate(workouts)
        if (w.get("duration_min") or 0) > 0 and w.get("sport_type") != "Other"
    ]
    if len(active_indices) < 4 or not _has_sport_clump(workouts):
        return workouts

    active_items = [workouts[i] for i in active_indices]
    by_sport: Dict[str, List[Dict[str, Any]]] = {}
    for item in active_items:
        by_sport.setdefault(item["sport_type"], []).append(item)

    if len(by_sport) < 2:
        return workouts

    reordered: List[Dict[str, Any]] = []
    prev_sport: Optional[str] = None
    while len(reordered) < len(active_items):
        candidates = [s for s, q in by_sport.items() if q and s != prev_sport]
        if not candidates:
            candidates = [s for s, q in by_sport.items() if q]
        chosen = max(candidates, key=lambda s: len(by_sport[s]))
        reordered.append(by_sport[chosen].pop(0))
        prev_sport = chosen

    result = list(workouts)
    for slot_idx, payload in zip(active_indices, reordered):
        slot = result[slot_idx]
        result[slot_idx] = {
            **payload,
            "day_offset": slot["day_offset"],
            "planned_date": slot["planned_date"],
        }
    return result


def _find_plan_defects(
    workouts: List[Dict[str, Any]],
    mode: str,
    duration_days: int,
    explicitly_requested_sports: List[str],
    valid_remove_ids: List[str],
    is_targeted_edit: bool,
) -> List[str]:
    if mode == "chat":
        return []
    defects: List[str] = []
    if not workouts and not valid_remove_ids:
        defects.append("Returned empty workouts for a planning request.")
        return defects
    if not is_targeted_edit and len(workouts) >= 4:
        present_offsets = {w.get("day_offset") for w in workouts}
        missing_offsets = [d for d in range(duration_days) if d not in present_offsets]
        if missing_offsets:
            defects.append(f"Missing day_offset entries for days: {missing_offsets[:10]}")
        present_sports = {w.get("sport_type") for w in workouts if (w.get("duration_min") or 0) > 0}
        missing_sports = [s for s in explicitly_requested_sports if s not in present_sports]
        if missing_sports:
            defects.append(f"Missing requested sport(s): {missing_sports}")
        if _has_sport_clump(workouts):
            defects.append("3+ consecutive days of the same sport; interleave sports evenly.")
    return defects


_EXPLICIT_SPORT_TERMS: Dict[str, tuple[str, ...]] = {
    "WeightTraining": ("gym", "strength", "weight", "weights", "lift", "lifting", "push", "pull", "legs", "hypertrophy"),
    "Run": ("run", "running", "jog"),
    "Ride": ("ride", "bike", "cycling", "spin"),
    "Swim": ("swim", "swimming"),
    "Tennis": ("tennis",),
    "Padel": ("padel",),
    "Badminton": ("badminton",),
}

_SPORT_ALIASES: Dict[str, str] = {
    "gym": "WeightTraining",
    "strength": "WeightTraining",
    "strength training": "WeightTraining",
    "strengthtraining": "WeightTraining",
    "weight training": "WeightTraining",
    "weighttraining": "WeightTraining",
    "weights": "WeightTraining",
    "weightlifting": "WeightTraining",
    "run": "Run",
    "running": "Run",
    "jog": "Run",
    "ride": "Ride",
    "bike": "Ride",
    "biking": "Ride",
    "cycling": "Ride",
    "swim": "Swim",
    "swimming": "Swim",
}


def _clean_line(text: Optional[str], max_len: int = 1000) -> str:
    return re.sub(r"[\r\n\x00-\x1f]+", " ", (text or "")).strip()[:max_len]


def _resolve_sports_context(
    prompt_lower: str,
    draft_plan: Optional[Dict[str, Any]],
    recent_sports: List[str],
    preferred_sports: List[str],
) -> tuple[List[str], List[str], str]:
    explicitly_requested_sports = [
        sport for sport, terms in _EXPLICIT_SPORT_TERMS.items() if any(t in prompt_lower for t in terms)
    ]
    draft_sports: List[str] = []
    if draft_plan and isinstance(draft_plan, dict):
        draft_sports = list(dict.fromkeys(
            w.get("sport_type")
            for w in draft_plan.get("workouts", [])
            if w.get("sport_type") and w.get("sport_type") != "Other"
        ))

    effective_sports = (
        explicitly_requested_sports
        or draft_sports
        or recent_sports
        or preferred_sports
    )

    if explicitly_requested_sports:
        sports_rule = (
            f"1. SPORTS (PROMPT OVERRIDE): Schedule ONLY requested sports {effective_sports} "
            f"(WeightTraining for gym/PPL/strength, Run, Ride, Swim, or racket/custom sports). Do NOT reject them for default Preferred Sports {preferred_sports} or add unrequested sports.\n"
        )
    elif draft_sports:
        sports_rule = (
            f"1. SPORTS (DRAFT PRESERVATION): Keep the sports from the current Draft Plan Preview {draft_sports} "
            "(unless the user asks to change a specific day's sport).\n"
        )
    elif recent_sports:
        sports_rule = (
            f"1. SPORTS (RECENT ACTIVITY): Schedule ONLY the athlete's recently practiced sports {recent_sports} "
            "(from their latest 20 activities in the last 90 days). Do NOT schedule inactive sports they have not done lately.\n"
        )
    else:
        sports_rule = f"1. SPORTS: Schedule ONLY athlete Preferred Sports {preferred_sports}.\n"

    return explicitly_requested_sports, effective_sports, sports_rule


def _build_system_prompt(sports_rule: str, rest_days: List[str], max_days: int, weekly_hours: float) -> str:
    return (
        "You are an elite endurance & hybrid strength coach. Return ONLY raw valid JSON.\n\n"
        "PRIORITY: (1) Athlete Request/Prompt & Draft edits override defaults; (2) Never duplicate Existing Planned Workouts; (3) Honor volume, rest days, and physiological metrics.\n"
        + sports_rule
        + f"2. REST DAYS: {rest_days or 'None'}. Use sport_type='Other', duration_min=0, distance_m=null unless prompt requests training on that day.\n"
        f"3. VOLUME & POLARIZATION: Max {max_days} active sessions per 7d; ~{int(weekly_hours * 60)} min per 7d (±10%). "
        "Apply 80/20 endurance polarization (~80% Zone 1-2 aerobic/easy @ RPE 4-6 / intensity 58-70, ~20% quality threshold/VO2max @ RPE 7-9 / intensity 80-92).\n"
        "4. WORKOUT SPECIFICITY (NO GENERIC FILLER):\n"
        "   - Endurance (Run/Ride/Swim): Set realistic distance_m when applicable. In 'warmup', 'main', 'cooldown', prescribe exact intervals, pace/HR/power/RPE targets (e.g. '8x400m @ 5K pace w/ 90s jog', '25m @ LTHR RPE 7.5').\n"
        "   - Strength (WeightTraining): Set distance_m=null. In 'main', list 3-4 specific exercises with sets x reps and RPE/RIR (e.g. 'Bench Press 3x6-8, Barbell Row 3x8-10, OHP 3x8-10 @ RPE 8').\n"
        "   - Racket/Custom (Tennis/Padel/Badminton/etc.): Prescribe drill/match intensity, footwork warmup, and recovery focus.\n"
        "5. INTERFERENCE & PROGRESSIVE LOAD: Alternate modalities across the week (never 3+ same-sport days in a row). Never place heavy Lower Body / Legs strength within 48h before Speed/Intervals or a Long Run; schedule weekend Long Runs when no conflict. "
        "For multi-week plans, build weekly volume ~5-10% across build weeks (W1->W2->W3) and schedule a ~70% deload every 4th week when duration >= 21 days.\n"
        "6. MODES & DYNAMIC EDITS: Multiple workouts/day are allowed if requested. "
        "Q&A -> if user asks a coaching/readiness question without requesting workout changes, set mode='chat', workouts=[], remove_workout_ids=[], answer in 'reasoning'. "
        "DRAFT EDIT -> if Draft Plan Preview is provided and user asks to tweak it, return the updated full draft plan preserving all unchanged days' sport_type, name, and duration_min. "
        "ADD -> ONLY new workout(s), remove_workout_ids=[]. "
        "REMOVE -> workouts=[], remove_workout_ids=[matching IDs]. "
        "SWAP day -> ONLY new workout(s) for that day + replaced ID in remove_workout_ids. "
        "FULL PLAN -> full schedule (day_offset 0..duration-1) + replaced IDs in remove_workout_ids. Never invent IDs.\n\n"
        "JSON SCHEMA (keep strings concise; omit warmup/main/cooldown on rest days):\n"
        '{"mode":"plan","reasoning":"1-2 sentences","remove_workout_ids":[],"workouts":[{'
        '"day_offset":0,"name":"Track 400m Intervals","sport_type":"Run",'
        '"duration_min":50,"distance_m":9000,"intensity":86,'
        '"warmup":"12m easy jog + 4x80m strides","main":"8x400m @ 5K pace (RPE 8.5) w/ 90s jog",'
        '"cooldown":"10m easy jog + stretch","note":"VO2max & running economy"}]}'
    )


def _normalize_workouts(
    items: List[Dict[str, Any]],
    start_date: datetime,
    duration_days: int,
    ai_mode: str,
    effective_sports: List[str],
    rest_days: List[str],
) -> tuple[List[Dict[str, Any]], List[str]]:
    normalized: List[Dict[str, Any]] = []
    disallowed_sports: List[str] = []
    allowed_sports = set(effective_sports)
    targeted_flag = (ai_mode == "chat") or (0 < len(items) < min(duration_days, 4))

    for item in items:
        try:
            raw_offset = int(item.get("day_offset", 0))
        except (TypeError, ValueError):
            raw_offset = 0
        day_offset = max(0, min(duration_days - 1, raw_offset))
        workout_date = start_date + timedelta(days=day_offset)

        try:
            raw_dur = item.get("target_duration_min")
            if raw_dur is None:
                raw_dur = item.get("duration_min", 0)
            duration_val = max(0, min(600, int(raw_dur or 0)))
        except (TypeError, ValueError):
            duration_val = 0

        dist_val = item.get("target_distance_m") or item.get("distance_m")
        intensity_val = item.get("target_intensity") or item.get("intensity")
        if isinstance(intensity_val, (int, float)):
            intensity_val = max(0.0, min(100.0, float(intensity_val)))

        raw_sport = item.get("sport_type") or (effective_sports[0] if effective_sports else "Run")
        sport_val = _SPORT_ALIASES.get(str(raw_sport).strip().lower(), raw_sport)
        name_val = str(item.get("name") or "Training Session")[:120]

        day_name = workout_date.strftime("%A")
        if day_name in rest_days and not targeted_flag:
            sport_val = "Other"
            name_val = "Rest & Recovery"
            duration_val = 0
            dist_val = None
            intensity_val = 0
            meta_val: Dict[str, Any] = {
                "structure": {"rest": True},
                "target_duration_min": 0,
                "reasoning": f"Designated rest day ({day_name})",
            }
        else:
            sanitized_item = item
            if effective_sports and sport_val != "Other" and sport_val not in allowed_sports:
                if str(sport_val) not in disallowed_sports:
                    disallowed_sports.append(str(sport_val))
                sport_val = effective_sports[day_offset % len(effective_sports)]
                if any(k in name_val.lower() for k in ("ride", "bike", "cycl", "spin", "swim", "run", "jog", "gym", "lift")):
                    name_val = f"{sport_val} Training"
                sanitized_item = {
                    "name": name_val,
                    "note": f"Adjusted to {sport_val} per athlete sport preferences",
                }
            meta_val = _normalize_plan_metadata(sanitized_item, int(duration_val or 0), intensity_val, sport_val)

        normalized.append({
            "day_offset": day_offset,
            "planned_date": workout_date.isoformat(),
            "name": name_val,
            "sport_type": sport_val,
            "duration_min": duration_val,
            "distance_m": dist_val,
            "intensity": intensity_val,
            "plan_metadata": meta_val,
        })
    return normalized, disallowed_sports


async def generate_adaptive_plan(
    db: AsyncSession,
    athlete_id: uuid.UUID,
    start_date: datetime,
    duration_days: int = 7,
    user_prompt: Optional[str] = None,
    chat_history: Optional[List[Dict[str, str]]] = None,
    draft_plan: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Analyzes historical load and athlete constraints, generates preview plan for any start date and duration.
    Strictly incorporates athlete preferred sports, rest days, weekly volume, max days per week, and custom prompt.
    """
    # 1. Fetch athlete and preferences
    res = await db.execute(
        select(Athlete)
        .where(Athlete.id == athlete_id)
        .options(selectinload(Athlete.training_preferences))
    )
    athlete = res.scalar_one_or_none()
    if not athlete:
        raise ValueError(f"Athlete {athlete_id} not found")

    prefs: Optional[TrainingPreference] = athlete.training_preferences
    if not prefs:
        prefs = await athlete_service.get_or_create_training_preferences(db, athlete.id)

    load_summary = await calculate_athlete_training_load(db, athlete_id, days_back=28)

    # Fetch existing planned activities in the target window so the AI coach can modify or remove them
    end_date = start_date + timedelta(days=duration_days)
    existing_res = await db.execute(
        select(Activity).where(
            Activity.athlete_id == athlete_id,
            Activity.status == ActivityStatus.planned,
            Activity.planned_date.isnot(None),
            Activity.planned_date >= start_date,
            Activity.planned_date < end_date,
        )
    )
    existing_planned = [
        act
        for act in existing_res.scalars().all()
        if getattr(act, "id", None) is not None and getattr(act, "planned_date", None) is not None
    ]
    existing_by_id = {str(act.id): act for act in existing_planned}
    existing_planned_payload = [
        {
            "id": str(act.id),
            "date": act.planned_date.strftime("%Y-%m-%d"),
            "weekday": act.planned_date.strftime("%A"),
            "name": act.name,
            "sport_type": act.sport_type,
            "duration_min": act.duration_min or 0,
        }
        for act in existing_planned
    ]

    preferred_sports = athlete.preferred_sports or ["Run", "Ride"]
    weekly_hours = athlete.weekly_training_hours if athlete.weekly_training_hours is not None else 6.0
    max_days = prefs.max_days_per_week if prefs and prefs.max_days_per_week is not None else 6
    rest_days = prefs.rest_day_preference or []
    split_notes = prefs.split_notes or ""
    sport_targets = prefs.sport_targets or {}

    # Compact calendar mapping
    calendar_context = ", ".join(
        f"{day}:{(start_date + timedelta(days=day)).strftime('%Y-%m-%d(%a)')}"
        + ("[REST]" if (start_date + timedelta(days=day)).strftime("%A") in rest_days else "")
        for day in range(duration_days)
    )

    prompt_lower = (user_prompt or "").lower()
    recent_sports = load_summary.get("recent_sports") or []
    explicitly_requested_sports, effective_sports, sports_rule = _resolve_sports_context(
        prompt_lower, draft_plan, recent_sports, preferred_sports
    )
    system_prompt = _build_system_prompt(sports_rule, rest_days, max_days, weekly_hours)

    metrics_parts = [
        f"FTP={athlete.ftp}W" if athlete.ftp else None,
        f"Pace={athlete.threshold_pace}min/km" if athlete.threshold_pace else None,
        f"Weight={athlete.weight}kg" if athlete.weight else None,
        f"MaxHR={athlete.max_hr}bpm" if athlete.max_hr else None,
        f"LTHR={athlete.lthr}bpm" if athlete.lthr else None,
    ]
    metrics_str = ", ".join(p for p in metrics_parts if p) or "None"
    load_str = (
        f"28d_activities={load_summary.get('total_activities', 0)}, "
        f"avg_weekly_hrs={load_summary.get('average_weekly_hours', 0)}h, "
        f"total_28d_hrs={load_summary.get('total_duration_hours', 0)}h, "
        f"total_28d_km={load_summary.get('total_distance_km', 0)}km, "
        f"sport_mins={load_summary.get('sport_distribution', {})}"
    )

    safe_user_prompt = _clean_line(user_prompt, 1000)
    safe_split_notes = _clean_line(split_notes, 500)
    safe_athlete_name = _clean_line(athlete.name, 100) or "Athlete"

    history_lines = ""
    if chat_history:
        recent_turns = [
            f"{t.get('role', 'user')}: {_clean_line(str(t.get('content', '')), 160)}"
            for t in chat_history[-6:]
            if t.get("content")
        ]
        if recent_turns:
            history_lines = "Recent Chat History:\n" + "\n".join(recent_turns) + "\n"

    draft_line = ""
    if draft_plan and isinstance(draft_plan, dict) and draft_plan.get("workouts"):
        compact_draft = [
            {
                "day_offset": w.get("day_offset", 0),
                "name": _clean_line(str(w.get("name", "")), 80),
                "sport_type": _clean_line(str(w.get("sport_type", "")), 40),
                "duration_min": w.get("duration_min", 0),
            }
            for w in draft_plan.get("workouts", [])[:60]
        ]
        draft_line = f"Draft Plan Preview to Refine: {json.dumps(compact_draft)}\n"

    def build_user_prompt(
        chunk_start: datetime,
        chunk_days: int,
        chunk_cal: str,
        chunk_existing: List[Dict[str, Any]],
        extra_note: str = "",
    ) -> str:
        prompt_text = safe_user_prompt or "None"
        if extra_note:
            prompt_text = f"{prompt_text} ({extra_note})" if safe_user_prompt else extra_note
        return (
            f"Athlete: {safe_athlete_name}\n"
            f"Preferred Sports: {preferred_sports}\n"
            f"Recent Active Sports (last 90d, up to 20 activities): {recent_sports or 'None'}\n"
            f"Weekly Training Hours Target: {weekly_hours} hours/week\n"
            f"Max Days Per Week: {max_days}\n"
            f"Designated Rest Days: {rest_days}\n"
            f"Training Focus & Split Notes: {safe_split_notes or 'None'}\n"
            f"Athlete Request / Chat Prompt: {prompt_text}\n"
            f"Metrics: {metrics_str}\n"
            + (f"Sport Targets: {sport_targets}\n" if sport_targets else "")
            + f"Recent 4-week load: {load_str}\n"
            + history_lines
            + draft_line
            + f"Existing Planned Workouts in Window: {json.dumps(chunk_existing)}\n"
            f"Plan start date: {chunk_start.isoformat()}\n"
            f"Duration: {chunk_days} days\n"
            f"Calendar: {chunk_cal}"
        )

    client = AIClient()
    is_targeted_prompt = bool(draft_plan) or any(
        re.search(rf"\b{v}\w*\b", prompt_lower)
        for v in ("add", "remove", "delete", "clear", "drop", "cancel", "swap")
    ) or prompt_lower.endswith("?")

    if duration_days > 7 and not is_targeted_prompt:
        chunks = []
        for offset in range(0, duration_days, 7):
            c_days = min(7, duration_days - offset)
            c_start = start_date + timedelta(days=offset)
            c_cal = ", ".join(
                f"{d}:{(c_start + timedelta(days=d)).strftime('%Y-%m-%d(%a)')}"
                + ("[REST]" if (c_start + timedelta(days=d)).strftime("%A") in rest_days else "")
                for d in range(c_days)
            )
            c_end_date = (c_start + timedelta(days=c_days)).date()
            c_existing = [
                ew for ew in existing_planned_payload
                if c_start.date().isoformat() <= ew["date"] < c_end_date.isoformat()
            ]
            week_num = (offset // 7) + 1
            week_theme = (
                f"Week {week_num}: deload (~70% volume)"
                if week_num == 4
                else f"Week {week_num} of {(duration_days + 6) // 7}: progressive overload"
            )
            chunks.append((offset, c_days, build_user_prompt(c_start, c_days, c_cal, c_existing, week_theme)))

        chunk_outputs = await asyncio.gather(
            *(client.generate_json(system_prompt, c_prompt) for _, _, c_prompt in chunks)
        )
        merged_workouts: List[Dict[str, Any]] = []
        merged_removes: List[str] = []
        reasonings: List[str] = []
        for (offset, _, _), c_out in zip(chunks, chunk_outputs):
            if c_out.get("reasoning"):
                reasonings.append(c_out["reasoning"])
            merged_removes.extend(str(rid) for rid in (c_out.get("remove_workout_ids") or []))
            for w in c_out.get("workouts", []):
                merged_workouts.append({**w, "day_offset": int(w.get("day_offset", 0)) + offset})
        ai_output = {
            "mode": "plan",
            "reasoning": " ".join(reasonings[:2]) or "Adaptive multi-week progressive plan.",
            "remove_workout_ids": merged_removes,
            "workouts": merged_workouts,
        }
    else:
        user_prompt_text = build_user_prompt(start_date, duration_days, calendar_context, existing_planned_payload)
        ai_output = await client.generate_json(system_prompt, user_prompt_text)

    ai_mode = str(ai_output.get("mode", "plan")).lower()
    raw_workouts = ai_output.get("workouts", [])
    is_targeted_edit = (ai_mode == "chat") or (0 < len(raw_workouts) < min(duration_days, 4))
    workouts, disallowed_sports = _normalize_workouts(
        raw_workouts, start_date, duration_days, ai_mode, effective_sports, rest_days
    )

    raw_remove_ids = [str(rid) for rid in (ai_output.get("remove_workout_ids") or [])]
    valid_remove_ids: List[str] = []
    seen_remove = set()
    for rid in raw_remove_ids:
        if rid in existing_by_id and rid not in seen_remove:
            valid_remove_ids.append(rid)
            seen_remove.add(rid)

    # Validation + single targeted repair pass (only when LLM is configured and defects remain)
    wants_remove_only = any(
        re.search(rf"\b{v}\w*\b", prompt_lower) for v in ("remove", "delete", "clear", "drop", "cancel", "wipe")
    ) and not any(
        re.search(rf"\b{v}\w*\b", prompt_lower) for v in ("add", "create", "generate", "change", "replace", "swap", "replan")
    )
    if not wants_remove_only and ai_mode != "chat":
        defects = _find_plan_defects(
            workouts, ai_mode, duration_days, explicitly_requested_sports, valid_remove_ids, is_targeted_edit
        )
        if disallowed_sports:
            defects.append(f"Disallowed sport(s) {disallowed_sports}; use ONLY {effective_sports}.")
        if defects and client.api_url:
            repair_prompt = (
                f"Fix ONLY these issues in your previous JSON plan for '{user_prompt or 'training plan'}': "
                + "; ".join(defects)
                + f"\nPrevious workouts: {json.dumps([{'day_offset': w['day_offset'], 'name': w['name'], 'sport_type': w['sport_type'], 'duration_min': w['duration_min']} for w in workouts])}"
                + "\nReturn the corrected full JSON object matching the schema."
            )
            repaired_output = await client.generate_json(system_prompt, repair_prompt, timeout=20.0)
            if repaired_output.get("workouts"):
                workouts, _ = _normalize_workouts(
                    repaired_output["workouts"], start_date, duration_days, ai_mode, effective_sports, rest_days
                )
                if repaired_output.get("reasoning"):
                    ai_output["reasoning"] = repaired_output["reasoning"]

        # Deterministic Python safety net: break up any 3+ consecutive same-sport clumps
        workouts = _interleave_clumped_workouts(workouts)

    # Guardrail: only auto-replace overlapping planned workouts when regenerating a full/bulk
    # schedule (not for targeted additions or explicit double-session requests).
    wants_add = any(
        phrase in prompt_lower
        for phrase in ("add ", "add a ", "add an ", "double", "second workout", "two-a-day", "2 workouts", "two workouts", "extra session", "plus ")
    ) and not any(
        phrase in prompt_lower
        for phrase in ("replace", "instead", "regenerate", "replan")
    )
    if len(workouts) >= min(duration_days, 4) and existing_planned and not wants_add:
        new_dates = {
            datetime.fromisoformat(w["planned_date"]).date()
            for w in workouts
            if w.get("planned_date")
        }
        for act in existing_planned:
            act_id_str = str(act.id)
            if act.planned_date.date() in new_dates and act_id_str not in seen_remove:
                valid_remove_ids.append(act_id_str)
                seen_remove.add(act_id_str)

    removed_workouts = [
        {
            "id": rid,
            "name": existing_by_id[rid].name,
            "sport_type": existing_by_id[rid].sport_type,
            "planned_date": existing_by_id[rid].planned_date.isoformat(),
            "duration_min": existing_by_id[rid].duration_min or 0,
        }
        for rid in valid_remove_ids
    ]

    return {
        "athlete_id": str(athlete_id),
        "mode": ai_mode,
        "start_date": start_date.isoformat(),
        "week_start_date": start_date.isoformat(),
        "duration_days": duration_days,
        "reasoning": ai_output.get("reasoning", "Adaptive progression based on recent volume and preferences."),
        "workouts": workouts,
        "remove_workout_ids": valid_remove_ids,
        "removed_workouts": removed_workouts,
    }


async def confirm_adaptive_plan(
    db: AsyncSession,
    athlete_id: uuid.UUID,
    plan_data: Dict[str, Any],
) -> WeekPlan:
    """
    Persists confirmed preview plan into WeekPlan container and Activity rows in DB.
    Works for any plan duration (e.g. 7 days, 14 days, 28-day month).
    """
    raw_start = plan_data.get("start_date") or plan_data.get("week_start_date")
    if raw_start:
        if isinstance(raw_start, datetime):
            start_date = raw_start
        else:
            start_date = datetime.fromisoformat(raw_start)
    else:
        start_date = datetime.now(timezone.utc)

    # Remove explicitly targeted planned workouts (or all planned workouts in window if requested)
    raw_remove_ids = plan_data.get("remove_workout_ids") or []
    target_remove_uuids: List[uuid.UUID] = []
    for rid in raw_remove_ids:
        try:
            target_remove_uuids.append(rid if isinstance(rid, uuid.UUID) else uuid.UUID(str(rid)))
        except (ValueError, TypeError):
            continue

    if target_remove_uuids:
        await db.execute(
            delete(Activity).where(
                Activity.athlete_id == athlete_id,
                Activity.status == ActivityStatus.planned,
                Activity.id.in_(target_remove_uuids),
            )
        )

    if plan_data.get("replace_existing_planned"):
        duration_days = int(plan_data.get("duration_days") or 7)
        end_date = start_date + timedelta(days=duration_days)
        await db.execute(
            delete(Activity).where(
                Activity.athlete_id == athlete_id,
                Activity.status == ActivityStatus.planned,
                Activity.planned_date.isnot(None),
                Activity.planned_date >= start_date,
                Activity.planned_date < end_date,
            )
        )

    # Create WeekPlan container
    week_plan = WeekPlan(
        athlete_id=athlete_id,
        week_start_date=start_date,
        status="confirmed",
        ai_reasoning=plan_data.get("reasoning"),
    )
    db.add(week_plan)
    await db.flush()

    for item in plan_data.get("workouts", []):
        if "planned_date" in item and item["planned_date"]:
            if isinstance(item["planned_date"], datetime):
                planned_dt = item["planned_date"]
            else:
                planned_dt = datetime.fromisoformat(item["planned_date"])
        else:
            day_offset = item.get("day_offset", 0)
            planned_dt = start_date + timedelta(days=day_offset)

        duration_val = item.get("duration_min") or item.get("target_duration_min")
        distance_val = item.get("distance_m") or item.get("target_distance_m")
        intensity_val = item.get("intensity") or item.get("target_intensity")

        activity = Activity(
            athlete_id=athlete_id,
            week_plan_id=week_plan.id,
            source=ActivitySource.ai_generated,
            status=ActivityStatus.planned,
            name=item.get("name"),
            sport_type=item.get("sport_type"),
            planned_date=planned_dt,
            duration_min=duration_val,
            distance_m=distance_val,
            intensity=intensity_val,
            plan_metadata=item.get("plan_metadata", {}),
        )
        db.add(activity)

    await db.commit()
    await db.refresh(week_plan)
    return week_plan


async def generate_weekly_recap(
    db: AsyncSession,
    athlete_id: uuid.UUID,
    week_start: datetime,
    duration_days: int = 7,
) -> Dict[str, Any]:
    """
    Compares completed vs planned activities for the designated time window.
    Includes planned, completed (including unplanned completed), missed, and modified activities.
    """
    week_end = week_start + timedelta(days=duration_days)
    activities = await activities_service.get_activities_by_date_range(
        db, athlete_id, week_start, week_end - timedelta(microseconds=1)
    )

    planned_count = sum(1 for a in activities if a.status in [ActivityStatus.planned, ActivityStatus.missed])
    completed_count = sum(1 for a in activities if a.status in [ActivityStatus.completed, ActivityStatus.modified])
    total_completed_min = sum(
        ((a.metrics.duration_min if a.metrics and a.metrics.duration_min else a.duration_min) or 0)
        for a in activities if a.status in [ActivityStatus.completed, ActivityStatus.modified]
    )

    total_target = planned_count + completed_count
    compliance = round(completed_count / total_target * 100, 1) if total_target > 0 else 100.0

    return {
        "athlete_id": str(athlete_id),
        "start_date": week_start.isoformat(),
        "end_date": week_end.isoformat(),
        "week_start": week_start.isoformat(),
        "week_end": week_end.isoformat(),
        "duration_days": duration_days,
        "planned_sessions": planned_count,
        "completed_sessions": completed_count,
        "compliance_rate": compliance,
        "total_completed_hours": round(total_completed_min / 60.0, 2),
        "summary": f"Completed {completed_count} sessions totaling {round(total_completed_min / 60.0, 1)} hours.",
    }

