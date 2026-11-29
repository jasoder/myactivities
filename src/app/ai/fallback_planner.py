import json
import re
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

_WEEKDAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
_WEEKDAY_MAP = {
    "monday": "Monday", "mon": "Monday",
    "tuesday": "Tuesday", "tue": "Tuesday", "tues": "Tuesday",
    "wednesday": "Wednesday", "wed": "Wednesday",
    "thursday": "Thursday", "thu": "Thursday", "thur": "Thursday", "thurs": "Thursday",
    "friday": "Friday", "fri": "Friday",
    "saturday": "Saturday", "sat": "Saturday",
    "sunday": "Sunday", "sun": "Sunday",
}
_SPORT_KEYWORDS = {
    "gym": "WeightTraining", "strength": "WeightTraining", "weight": "WeightTraining",
    "weights": "WeightTraining", "lift": "WeightTraining", "lifting": "WeightTraining",
    "push": "WeightTraining", "pull": "WeightTraining", "legs": "WeightTraining",
    "run": "Run", "running": "Run", "jog": "Run",
    "ride": "Ride", "bike": "Ride", "cycling": "Ride", "spin": "Ride",
    "swim": "Swim", "swimming": "Swim",
    "tennis": "Tennis", "padel": "Padel", "badminton": "Badminton",
    "rest": "Other",
}

_SPORT_TEMPLATES: Dict[str, List[Dict[str, Any]]] = {
    "Run": [
        {
            "name": "Tempo Intervals Run",
            "sport_type": "Run",
            "base_duration": 45,
            "target_distance_m": 8000.0,
            "target_intensity": 85.0,
            "structure": {
                "warmup": {"duration_min": 10, "description": "Easy jog"},
                "main_set": [{"intervals": 3, "duration_min": 8, "intensity": "Zone 4 Tempo", "recovery_min": 2}],
                "cooldown": {"duration_min": 5, "description": "Walking cool-down"},
            },
            "reasoning": "Lactate threshold stimulus and anaerobic buffer expansion",
        },
        {
            "name": "Aerobic Base Run",
            "sport_type": "Run",
            "base_duration": 50,
            "target_distance_m": 9000.0,
            "target_intensity": 68.0,
            "structure": {
                "warmup": {"duration_min": 5, "description": "Brisk walk to easy jog"},
                "main_set": [{"intervals": 1, "duration_min": 40, "intensity": "Zone 2 Steady", "recovery_min": 0}],
                "cooldown": {"duration_min": 5, "description": "Gentle jog"},
            },
            "reasoning": "Mitochondrial development and fat oxidation capacity",
        },
        {
            "name": "VO2 Max Speed Run",
            "sport_type": "Run",
            "base_duration": 40,
            "target_distance_m": 7000.0,
            "target_intensity": 90.0,
            "structure": {
                "warmup": {"duration_min": 10, "description": "Dynamic drills & progressive strides"},
                "main_set": [{"intervals": 5, "duration_min": 3, "intensity": "Zone 5 Max Aerobic", "recovery_min": 2.5}],
                "cooldown": {"duration_min": 5, "description": "Walking cool-down"},
            },
            "reasoning": "Peak aerobic capacity expansion and neuromuscular velocity",
        },
        {
            "name": "Long Endurance Run",
            "sport_type": "Run",
            "base_duration": 80,
            "target_distance_m": 15000.0,
            "target_intensity": 70.0,
            "structure": {
                "warmup": {"duration_min": 10, "description": "Easy conversation pace"},
                "main_set": [{"intervals": 1, "duration_min": 60, "intensity": "Zone 2 Long Aerobic", "recovery_min": 0}],
                "cooldown": {"duration_min": 10, "description": "Walking cool-down"},
            },
            "reasoning": "Musculoskeletal durability and glycogen depletion resilience",
        },
        {
            "name": "Easy Recovery Jog",
            "sport_type": "Run",
            "base_duration": 30,
            "target_distance_m": 4500.0,
            "target_intensity": 60.0,
            "structure": {
                "warmup": {"duration_min": 5, "description": "Gentle walk"},
                "main_set": [{"intervals": 1, "duration_min": 20, "intensity": "Zone 1 Active Recovery", "recovery_min": 0}],
                "cooldown": {"duration_min": 5, "description": "Light calf & hamstring stretching"},
            },
            "reasoning": "Promote blood flow and expedite clearance without structural fatigue",
        },
    ],
    "Ride": [
        {
            "name": "Sweet Spot Intervals Ride",
            "sport_type": "Ride",
            "base_duration": 60,
            "target_distance_m": 28000.0,
            "target_intensity": 86.0,
            "structure": {
                "warmup": {"duration_min": 10, "description": "Progressive cadence spin"},
                "main_set": [{"intervals": 3, "duration_min": 10, "intensity": "Sweet Spot 88-93% FTP", "recovery_min": 3}],
                "cooldown": {"duration_min": 10, "description": "Easy spinning"},
            },
            "reasoning": "High-efficiency aerobic engine and threshold power progression",
        },
        {
            "name": "Base Endurance Ride",
            "sport_type": "Ride",
            "base_duration": 65,
            "target_distance_m": 30000.0,
            "target_intensity": 68.0,
            "structure": {
                "warmup": {"duration_min": 10, "description": "Easy spin"},
                "main_set": [{"intervals": 1, "duration_min": 45, "intensity": "Zone 2 Aerobic", "recovery_min": 0}],
                "cooldown": {"duration_min": 10, "description": "Cool down spin"},
            },
            "reasoning": "Capillary density and aerobic efficiency",
        },
        {
            "name": "VO2 Max Hill Repeats Ride",
            "sport_type": "Ride",
            "base_duration": 50,
            "target_distance_m": 22000.0,
            "target_intensity": 92.0,
            "structure": {
                "warmup": {"duration_min": 15, "description": "Gradual ramp-up with high cadence openers"},
                "main_set": [{"intervals": 5, "duration_min": 3, "intensity": "Zone 5 VO2 Max 110-115% FTP", "recovery_min": 3}],
                "cooldown": {"duration_min": 10, "description": "Easy spin down"},
            },
            "reasoning": "Cardiac stroke volume expansion and high-power repeatability",
        },
        {
            "name": "Long Weekend Ride",
            "sport_type": "Ride",
            "base_duration": 95,
            "target_distance_m": 45000.0,
            "target_intensity": 70.0,
            "structure": {
                "warmup": {"duration_min": 10, "description": "Gradual spin up"},
                "main_set": [{"intervals": 1, "duration_min": 75, "intensity": "Zone 2 Endurance", "recovery_min": 0}],
                "cooldown": {"duration_min": 10, "description": "Gentle spin down"},
            },
            "reasoning": "Extended fat oxidation and metabolic endurance",
        },
        {
            "name": "Recovery Spin",
            "sport_type": "Ride",
            "base_duration": 35,
            "target_distance_m": 15000.0,
            "target_intensity": 55.0,
            "structure": {
                "warmup": {"duration_min": 5, "description": "Light resistance"},
                "main_set": [{"intervals": 1, "duration_min": 25, "intensity": "Zone 1 Light Spinning", "recovery_min": 0}],
                "cooldown": {"duration_min": 5, "description": "Gentle spin"},
            },
            "reasoning": "Flush lactic metabolites with minimal neuromuscular stress",
        },
    ],
    "Swim": [
        {
            "name": "Pace & Threshold Intervals Swim",
            "sport_type": "Swim",
            "base_duration": 45,
            "target_distance_m": 2200.0,
            "target_intensity": 82.0,
            "structure": {
                "warmup": {"duration_min": 10, "description": "200m easy choice + 100m kick"},
                "main_set": [{"intervals": 6, "duration_min": 4, "intensity": "CSS Threshold Pace", "recovery_min": 1}],
                "cooldown": {"duration_min": 5, "description": "150m easy backstroke / breaststroke"},
            },
            "reasoning": "Critical swim speed maintenance and pacing discipline",
        },
        {
            "name": "Aerobic Distance Swim",
            "sport_type": "Swim",
            "base_duration": 50,
            "target_distance_m": 2500.0,
            "target_intensity": 70.0,
            "structure": {
                "warmup": {"duration_min": 10, "description": "300m easy warm-up"},
                "main_set": [{"intervals": 1, "duration_min": 35, "intensity": "Steady Zone 2 Freestyle", "recovery_min": 0}],
                "cooldown": {"duration_min": 5, "description": "100m easy cool-down"},
            },
            "reasoning": "Upper body cardiovascular base and stroke consistency",
        },
    ],
    "WeightTraining": [
        {
            "name": "Push Day Strength (Chest, Shoulders, Triceps)",
            "sport_type": "WeightTraining",
            "base_duration": 55,
            "target_distance_m": 0.0,
            "target_intensity": 78.0,
            "structure": {
                "warmup": {"duration_min": 10, "description": "Shoulder mobility and scapular push-ups"},
                "main_set": [{"intervals": 4, "duration_min": 9, "intensity": "Bench Press, Overhead Press, Dips & Lateral Raises", "recovery_min": 2}],
                "cooldown": {"duration_min": 5, "description": "Chest and triceps stretch"},
            },
            "reasoning": "Upper body pressing strength and hypertrophy stimulus",
        },
        {
            "name": "Pull Day Strength (Back, Biceps, Rear Delts)",
            "sport_type": "WeightTraining",
            "base_duration": 55,
            "target_distance_m": 0.0,
            "target_intensity": 78.0,
            "structure": {
                "warmup": {"duration_min": 10, "description": "Band pull-aparts and thoracic rotations"},
                "main_set": [{"intervals": 4, "duration_min": 9, "intensity": "Pull-Ups, Barbell Rows, Face Pulls & Curls", "recovery_min": 2}],
                "cooldown": {"duration_min": 5, "description": "Lat and forearm stretch"},
            },
            "reasoning": "Posterior upper body strength, posture, and pulling power",
        },
        {
            "name": "Legs Day Strength (Quads, Hamstrings, Glutes)",
            "sport_type": "WeightTraining",
            "base_duration": 60,
            "target_distance_m": 0.0,
            "target_intensity": 82.0,
            "structure": {
                "warmup": {"duration_min": 10, "description": "Hip opener drills and bodyweight squats"},
                "main_set": [{"intervals": 4, "duration_min": 10, "intensity": "Back Squats, Romanian Deadlifts, Lunges & Calves", "recovery_min": 2.5}],
                "cooldown": {"duration_min": 5, "description": "Hip flexor and hamstring stretch"},
            },
            "reasoning": "Lower body maximal strength, running resilience, and power",
        },
    ],
    "Other": [
        {
            "name": "Active Recovery & Mobility",
            "sport_type": "Other",
            "base_duration": 30,
            "target_distance_m": 0.0,
            "target_intensity": 50.0,
            "structure": {
                "warmup": {"duration_min": 5, "description": "Dynamic stretching"},
                "main_set": [{"intervals": 1, "duration_min": 20, "intensity": "Mobility & core", "recovery_min": 0}],
                "cooldown": {"duration_min": 5, "description": "Static stretch"},
            },
            "reasoning": "Promote recovery and soft tissue health",
        },
    ],
}


def _build_workout_entry(
    day_offset: int,
    template: Dict[str, Any],
    duration_min: int,
    distance_m: float,
    name: Optional[str] = None,
    extra_meta: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    warmup_min = max(5, int(duration_min * 0.15))
    cooldown_min = max(5, int(duration_min * 0.12))
    main_min = max(5, duration_min - warmup_min - cooldown_min)
    main_template = template["structure"]["main_set"][0]
    plan_meta: Dict[str, Any] = {
        "structure": {
            "warmup": {"duration_min": warmup_min, "description": template["structure"]["warmup"]["description"]},
            "main_set": [{
                "intervals": main_template["intervals"],
                "duration_min": main_min,
                "intensity": main_template["intensity"],
                "recovery_min": main_template.get("recovery_min", 2),
            }],
            "cooldown": {"duration_min": cooldown_min, "description": template["structure"]["cooldown"]["description"]},
        },
        "target_duration_min": duration_min,
        "target_intensity": template["target_intensity"],
        "reasoning": template["reasoning"],
    }
    if extra_meta:
        plan_meta.update(extra_meta)
    return {
        "day_offset": day_offset,
        "name": name or template["name"],
        "sport_type": template["sport_type"],
        "target_duration_min": duration_min,
        "target_distance_m": distance_m,
        "target_intensity": template["target_intensity"],
        "plan_metadata": plan_meta,
    }


def _parse_prompt_context(user_prompt: str) -> Dict[str, Any]:
    duration = 7
    match = re.search(r"(\d+)-day", user_prompt) or re.search(r"Duration:\s*(\d+)", user_prompt)
    if match:
        duration = int(match.group(1))

    preferred_sports = ["Run", "Ride"]
    sports_match = re.search(r"Preferred Sports:\s*\[(.*?)\]", user_prompt)
    if sports_match:
        parsed = [s.strip(" '\"") for s in sports_match.group(1).split(",") if s.strip(" '\"")]
        if parsed:
            preferred_sports = parsed

    rest_days: List[str] = []
    rest_match = re.search(r"Designated Rest Days:\s*\[(.*?)\]", user_prompt)
    if rest_match:
        rest_days = [d.strip(" '\"") for d in rest_match.group(1).split(",") if d.strip(" '\"")]

    weekly_hours = 6.0
    hours_match = re.search(r"Weekly Training Hours Target:\s*([0-9.]+)", user_prompt)
    if hours_match:
        try:
            weekly_hours = float(hours_match.group(1))
        except ValueError:
            pass

    max_days = 6
    max_days_match = re.search(r"Max Days Per Week:\s*(\d+)", user_prompt)
    if max_days_match:
        try:
            max_days = int(max_days_match.group(1))
        except ValueError:
            pass

    notes_match = re.search(r"Training Focus & Split Notes:\s*([^\n]+)", user_prompt)
    split_notes = (
        notes_match.group(1).strip()
        if notes_match and notes_match.group(1).strip() not in ("None specified", "None")
        else ""
    )

    req_match = re.search(r"Athlete Request / Chat Prompt:\s*([^\n]+)", user_prompt)
    user_request = (
        req_match.group(1).strip()
        if req_match and req_match.group(1).strip() not in ("None specified", "None")
        else ""
    )

    start_date = None
    date_match = re.search(r"Plan start date:\s*([^\s\n]+)", user_prompt)
    if date_match:
        try:
            start_date = datetime.fromisoformat(date_match.group(1))
        except Exception:
            pass

    existing_workouts: List[Dict[str, Any]] = []
    existing_match = re.search(r"Existing Planned Workouts in Window:\s*(\[[^\n]*\])", user_prompt)
    if existing_match:
        try:
            existing_workouts = json.loads(existing_match.group(1))
        except Exception:
            existing_workouts = []

    return {
        "duration": duration,
        "preferred_sports": preferred_sports,
        "rest_days": rest_days,
        "weekly_hours": weekly_hours,
        "max_days": max_days,
        "split_notes": split_notes,
        "user_request": user_request,
        "start_date": start_date,
        "existing_workouts": existing_workouts,
    }


def _answer_qa_question(user_prompt: str, existing_workouts: List[Dict[str, Any]]) -> Dict[str, Any]:
    new_load_match = re.search(
        r"28d_activities=(\d+),\s*avg_weekly_hrs=([0-9.-]+)h,\s*total_28d_hrs=([0-9.-]+)h,\s*total_28d_km=([0-9.-]+)km",
        user_prompt,
    )
    load_match = re.search(r"CTL=([0-9.-]+),\s*ATL=([0-9.-]+),\s*TSB=([0-9.-]+),\s*28d_hrs=([0-9.-]+)", user_prompt)
    if new_load_match:
        acts, avg_w, hrs, km = new_load_match.groups()
        answer = (
            f"Over the last 28 days you've completed {acts} workouts totaling {hrs} hours ({km} km, ~{avg_w}h/week). "
            f"You currently have {len(existing_workouts)} planned workout(s) in this window."
        )
    elif load_match:
        ctl, atl, tsb, hrs = load_match.groups()
        tsb_f = float(tsb)
        readiness = "fresh and ready for quality work" if tsb_f > 5 else "fatigued—prioritize recovery or easy aerobic work" if tsb_f < -10 else "in a balanced, optimal training zone"
        answer = (
            f"Over the last 28 days you've logged {hrs} hours (Fitness CTL {ctl}, Fatigue ATL {atl}, Form TSB {tsb}). "
            f"Your readiness indicates you are {readiness}. "
            f"You currently have {len(existing_workouts)} planned workout(s) in this window."
        )
    else:
        answer = (
            f"You currently have {len(existing_workouts)} planned workout(s) in this window. "
            "Keep progressive overload gradual (~5–10% weekly) and prioritize easy recovery around hard sessions."
        )
    return {"mode": "chat", "reasoning": answer, "remove_workout_ids": [], "workouts": []}


def generate_fallback_response(user_prompt: str) -> Dict[str, Any]:
    """Deterministic workout and Q&A generator used when no external LLM is configured or available."""
    ctx = _parse_prompt_context(user_prompt)
    duration = ctx["duration"]
    preferred_sports = ctx["preferred_sports"]
    rest_days = ctx["rest_days"]
    weekly_hours = ctx["weekly_hours"]
    max_days = ctx["max_days"]
    split_notes = ctx["split_notes"]
    user_request = ctx["user_request"]
    start_date = ctx["start_date"]
    existing_workouts = ctx["existing_workouts"]

    req_lower = user_request.lower()
    mentioned_days = {
        full for abbr, full in _WEEKDAY_MAP.items() if re.search(rf"\b{abbr}\b", req_lower)
    }
    mentioned_sports = list(dict.fromkeys(
        sport for kw, sport in _SPORT_KEYWORDS.items() if re.search(rf"\b{kw}\w*\b", req_lower)
    ))

    remove_verbs = ("remove", "delete", "clear", "drop", "cancel", "wipe")
    replace_verbs = ("change", "replace", "swap", "update", "regenerate", "replan", "redo", "instead", "add", "create", "generate")
    add_verbs = ("add", "schedule", "insert", "include", "put", "double")
    targeted_replace_verbs = ("change", "replace", "swap", "update", "switch")

    wants_remove_only = (
        any(re.search(rf"\b{v}\w*\b", req_lower) for v in remove_verbs)
        and not any(re.search(rf"\b{v}\w*\b", req_lower) for v in replace_verbs)
    )

    question_starters = ("how ", "what ", "why ", "when ", "am i ", "should i ", "is my ", "can i ", "could i ", "recap")
    is_pure_question = (
        (req_lower.endswith("?") or req_lower.startswith(question_starters))
        and not any(re.search(rf"\b{v}", req_lower) for v in ("add", "create", "generate", "remove", "delete", "clear", "drop", "cancel", "change", "replace", "swap", "schedule", "make me", "give me", "build"))
    )
    if is_pure_question and user_request:
        return _answer_qa_question(user_prompt, existing_workouts)

    if wants_remove_only:
        matched_ids: List[str] = []
        for ew in existing_workouts:
            ew_id = ew.get("id")
            if not ew_id:
                continue
            if mentioned_days or mentioned_sports:
                day_ok = (not mentioned_days) or (ew.get("weekday") in mentioned_days)
                sport_ok = (not mentioned_sports) or (ew.get("sport_type") in mentioned_sports)
                if day_ok and sport_ok:
                    matched_ids.append(str(ew_id))
            else:
                matched_ids.append(str(ew_id))
        return {
            "reasoning": (
                f"Identified {len(matched_ids)} planned workout(s) to remove from your schedule."
                if matched_ids
                else "No matching planned workouts were found in this window to remove."
            ),
            "remove_workout_ids": matched_ids,
            "workouts": [],
        }

    def build_targeted_workout(day_offset: int, sport: str, idx: int = 0) -> Dict[str, Any]:
        templates_for_sport = _SPORT_TEMPLATES.get(sport) or _SPORT_TEMPLATES["Run"]
        template = templates_for_sport[idx % len(templates_for_sport)]
        keyword_matches = (
            ("easy", "easy"), ("recovery", "recovery"), ("base", "base"), ("long", "long"),
            ("vo2", "vo2"), ("speed", "vo2"), ("interval", "interval"), ("tempo", "tempo"),
            ("push", "push"), ("pull", "pull"), ("legs", "legs"),
        )
        for prompt_kw, name_kw in keyword_matches:
            if re.search(rf"\b{prompt_kw}\b", req_lower):
                matched_tpl = next((t for t in templates_for_sport if name_kw in t["name"].lower()), None)
                if matched_tpl:
                    template = matched_tpl
                    break
        dur_match = re.search(r"(\d+)\s*(?:min|minute|minutes|m)\b", req_lower)
        computed_duration = max(15, int(dur_match.group(1))) if dur_match else template["base_duration"]
        scale = computed_duration / max(15, template["base_duration"])
        computed_distance = round((template.get("target_distance_m") or 0.0) * scale, 1)
        return _build_workout_entry(day_offset, template, computed_duration, computed_distance)

    has_add_intent = any(re.search(rf"\b{v}\w*\b", req_lower) for v in add_verbs) or any(
        p in req_lower for p in ("two workouts", "2 workouts", "second workout", "two-a-day")
    )
    has_targeted_replace = bool(mentioned_days) and any(
        re.search(rf"\b{v}\w*\b", req_lower) for v in targeted_replace_verbs
    ) and not any(w in req_lower for w in ("whole week", "entire week", "all workouts", "them"))
    is_full_plan_request = bool(re.search(r"\b(whole week|entire week|full week|week plan|month|\d+\s*weeks?|\d+\s*days?|block)\b", req_lower))

    if (has_add_intent or has_targeted_replace) and (mentioned_days or mentioned_sports) and not is_full_plan_request:
        target_offsets: List[int] = []
        for d in range(duration):
            w_name = (start_date + timedelta(days=d)).strftime("%A") if start_date else _WEEKDAY_NAMES[d % 7]
            if not mentioned_days or w_name in mentioned_days:
                target_offsets.append(d)
                if not mentioned_days:
                    break

        wants_two_per_day = any(p in req_lower for p in ("two workouts", "2 workouts", "double", "two-a-day"))
        sports_to_add = mentioned_sports or [preferred_sports[0] if preferred_sports else "Run"]
        if wants_two_per_day and len(sports_to_add) == 1:
            second_sport = next((s for s in preferred_sports if s != sports_to_add[0]), sports_to_add[0])
            sports_to_add = [sports_to_add[0], second_sport]

        targeted_workouts = [
            build_targeted_workout(offset, sp, idx=idx)
            for offset in target_offsets
            for idx, sp in enumerate(sports_to_add)
        ]
        targeted_remove_ids = (
            [str(ew["id"]) for ew in existing_workouts if ew.get("id") and ew.get("weekday") in mentioned_days]
            if (has_targeted_replace and not has_add_intent)
            else []
        )
        action_word = "Replaced" if targeted_remove_ids else "Added"
        day_label = ", ".join(sorted(mentioned_days)) if mentioned_days else "your schedule"
        return {
            "reasoning": f"{action_word} {len(targeted_workouts)} workout(s) on {day_label} without overwriting the rest of your week.",
            "remove_workout_ids": targeted_remove_ids,
            "workouts": targeted_workouts,
        }

    active_sports = [s for s in mentioned_sports if s != "Other"] or preferred_sports
    sport_counts: Dict[str, int] = {}
    workouts: List[Dict[str, Any]] = []
    for week_idx in range((duration + 6) // 7):
        days_in_this_week = min(7, duration - (week_idx * 7))
        is_deload = week_idx == 3
        deload_multiplier = 0.7 if is_deload else 1.0
        active_days_count = 0

        for day_in_week in range(days_in_this_week):
            day = (week_idx * 7) + day_in_week
            weekday_name = (
                (start_date + timedelta(days=day)).strftime("%A")
                if start_date
                else _WEEKDAY_NAMES[day_in_week % 7]
            )
            if (weekday_name in rest_days) or (active_days_count >= max_days):
                workouts.append({
                    "day_offset": day,
                    "name": "Rest & Regeneration" if duration <= 7 else f"W{week_idx + 1} Rest & Regeneration",
                    "sport_type": "Other",
                    "target_duration_min": 0,
                    "target_distance_m": 0.0,
                    "target_intensity": 0.0,
                    "plan_metadata": {
                        "structure": {
                            "warmup": {"duration_min": 0, "description": "Rest"},
                            "main_set": [{"intervals": 1, "duration_min": 0, "intensity": "Complete Rest", "recovery_min": 0}],
                            "cooldown": {"duration_min": 0, "description": "Rest"},
                        },
                        "target_duration_min": 0,
                        "target_intensity": 0.0,
                        "reasoning": f"Scheduled rest on {weekday_name} per athlete preferences.",
                        "week_number": week_idx + 1,
                        "is_deload": is_deload,
                    },
                })
                continue

            active_days_count += 1
            sport = active_sports[(active_days_count - 1) % len(active_sports)]
            sport_idx = sport_counts.get(sport, 0)
            sport_counts[sport] = sport_idx + 1
            templates_for_sport = _SPORT_TEMPLATES.get(sport) or _SPORT_TEMPLATES["Run"]
            template = (
                _SPORT_TEMPLATES["Run"][1]
                if (sport == "Run" and workouts and "Legs" in workouts[-1].get("name", ""))
                else templates_for_sport[sport_idx % len(templates_for_sport)]
            )

            target_active_days = max(1, min(max_days, 7 - len([d for d in rest_days if d in _WEEKDAY_NAMES])))
            target_minutes_per_session = (weekly_hours * 60) / target_active_days
            volume_scale = target_minutes_per_session / max(30, template["base_duration"])
            computed_duration = max(20, int(template["base_duration"] * volume_scale * deload_multiplier))
            computed_distance = round(template["target_distance_m"] * volume_scale * deload_multiplier, 1) if template.get("target_distance_m") else 0.0
            workouts.append(
                _build_workout_entry(
                    day,
                    template,
                    computed_duration,
                    computed_distance,
                    name=template["name"] if duration <= 7 else f"W{week_idx + 1} {template['name']}",
                    extra_meta={"week_number": week_idx + 1, "is_deload": is_deload},
                )
            )

    period_desc = f"{duration}-day progressive block" if duration > 7 else "7-day microcycle"
    notes_fragment = f" Focus: {split_notes or user_request}." if (split_notes or user_request) else ""
    rest_fragment = f" Rest days on {', '.join(rest_days)}." if rest_days else ""
    wants_double = any(
        phrase in req_lower
        for phrase in ("double", "second workout", "two-a-day", "2 workouts", "add another", "extra session")
    )
    remove_ids = (
        [str(ew["id"]) for ew in existing_workouts if ew.get("id")]
        if (existing_workouts and not wants_double)
        else []
    )
    return {
        "reasoning": (
            f"Personalized periodized plan for a {period_desc}. "
            f"Tailored to {', '.join(active_sports)}, targeting ~{weekly_hours}h/week across max {max_days} days/week.{rest_fragment}{notes_fragment}"
        ),
        "remove_workout_ids": remove_ids,
        "workouts": workouts,
    }
