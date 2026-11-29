import pytest
import uuid
from datetime import datetime, timezone, timedelta
from unittest.mock import AsyncMock, patch, MagicMock
from urllib.parse import quote

from conftest import mock_app, mock_obj
from app.main import app

athlete_id = uuid.uuid4()
week_start = datetime(2026, 1, 5, 0, 0, 0, tzinfo=timezone.utc)


@pytest.mark.asyncio
async def test_strava_webhook_challenge():
    """Test Strava GET webhook verification."""
    async with mock_app() as client:
        with patch.dict("os.environ", {"STRAVA_VERIFY_TOKEN": "secret_token"}):
            res = await client.get(
                "/myactivities/strava/webhook?hub.mode=subscribe&hub.challenge=test_challenge&hub.verify_token=secret_token"
            )
            assert res.status_code == 200
            assert res.json() == {"hub.challenge": "test_challenge"}


@pytest.mark.asyncio
async def test_strava_webhook_event_trigger():
    """Test Strava POST webhook activity event dispatch."""
    async with mock_app() as client:
        with patch("app.services.strava_sync_service.sync_athlete_activities", new_callable=AsyncMock) as mock_sync:
            payload = {
                "object_type": "athlete",
                "object_id": 12345,
                "aspect_type": "update",
                "owner_id": 99999,
                "event_time": 1700000000,
            }
            res = await client.post("/myactivities/strava/webhook", json=payload)
            assert res.status_code == 200
            assert res.json() == {"status": "ok"}


@pytest.mark.asyncio
async def test_strava_sync_authenticated():
    """Test on-demand Strava sync using JWT authentication."""
    from app.services.auth_service import get_current_athlete
    from app.models.athlete import Athlete

    mock_athlete = mock_obj(id=athlete_id, spec=Athlete)

    async with mock_app() as client:
        app.dependency_overrides[get_current_athlete] = lambda: mock_athlete
        with patch("app.services.strava_sync_service.sync_athlete_activities", new_callable=AsyncMock) as mock_sync:
            mock_sync.return_value = {
                "processed": 5,
                "new": 2,
                "skipped": 3,
                "last_synced_at": datetime.now(timezone.utc).isoformat(),
            }
            res = await client.post("/myactivities/strava/sync", headers={"Authorization": "Bearer mock_token"})
            assert res.status_code == 200
            data = res.json()
            assert data["processed"] == 5
            assert data["new"] == 2
            mock_sync.assert_called_once()


@pytest.mark.asyncio
async def test_strava_oauth_callback_authenticated():
    """Test Strava OAuth callback with valid signed state bound to authenticated athlete."""
    from app.services.auth_service import get_current_athlete
    from app.core.security import create_oauth_state_token
    from app.models.athlete import Athlete

    mock_athlete = mock_obj(id=athlete_id, spec=Athlete)
    state_token = create_oauth_state_token(str(athlete_id), "test-nonce")

    async with mock_app() as client:
        app.dependency_overrides[get_current_athlete] = lambda: mock_athlete
        with patch("app.services.athlete_service.handle_strava_oauth_callback", new_callable=AsyncMock) as mock_oauth:
            mock_oauth.return_value = {
                "access_token": "jwt_token_123",
                "athlete_id": str(athlete_id),
                "connected": True,
            }
            res = await client.post(f"/myactivities/strava/oauth/callback?code=mock_strava_code&state={quote(state_token)}")
            assert res.status_code == 200
            data = res.json()
            assert data["connected"] is True
            mock_oauth.assert_called_once_with(mock_oauth.call_args[0][0], athlete_id, "mock_strava_code")


@pytest.mark.asyncio
async def test_ai_weekly_recap():
    """Test AI weekly recap / morning report."""
    from app.services.auth_service import get_current_athlete
    from app.models.athlete import Athlete

    mock_athlete = mock_obj(id=athlete_id, spec=Athlete)
    async with mock_app() as client:
        app.dependency_overrides[get_current_athlete] = lambda: mock_athlete
        with patch("app.api.routers.ai.generate_weekly_recap", new_callable=AsyncMock) as mock_recap:
            mock_recap.return_value = {
                "athlete_id": str(athlete_id),
                "week_start": week_start.isoformat(),
                "planned_sessions": 5,
                "completed_sessions": 5,
                "compliance_rate": 100.0,
                "total_completed_hours": 6.5,
                "summary": "Completed 5 sessions totaling 6.5 hours.",
            }

            url = f"/myactivities/ai/weekly-recap?week_start={quote(week_start.isoformat())}"
            res = await client.get(url)
            assert res.status_code == 200
            assert res.json()["compliance_rate"] == 100.0


@pytest.mark.asyncio
async def test_ai_client_fallback_and_custom_providers():
    from app.ai.client import AIClient

    with patch.dict("os.environ", {"AI_API_KEY": "", "AI_API_URL": "", "ANTHROPIC_API_KEY": "", "OPENAI_API_KEY": ""}, clear=True):
        client = AIClient()
        result = await client.generate_json("System prompt", "User prompt")
        assert "workouts" in result
        assert "reasoning" in result


    custom_client = AIClient(
        api_key="fake-custom-key",
        api_url="http://localhost:11434/v1",
    )
    assert custom_client.api_url == "http://localhost:11434/v1"
    assert custom_client.api_key == "fake-custom-key"

    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {
        "choices": [
            {
                "message": {
                    "content": '{"reasoning": "Local LLM plan", "workouts": []}'
                }
            }
        ]
    }
    mock_resp.raise_for_status = MagicMock()

    with patch("httpx.AsyncClient.post", new_callable=AsyncMock) as mock_post:
        mock_post.return_value = mock_resp
        res = await custom_client.generate_json("sys", "usr")
        assert res["reasoning"] == "Local LLM plan"
        assert mock_post.call_args[1]["headers"]["Authorization"] == "Bearer fake-custom-key"

    anthropic_client = AIClient(
        api_key="fake-anthropic-key",
        api_url="https://api.anthropic.com/v1/messages",
    )
    mock_anthropic_resp = MagicMock()
    mock_anthropic_resp.status_code = 200
    mock_anthropic_resp.json.return_value = {
        "content": [
            {
                "text": '{"reasoning": "Anthropic plan", "workouts": []}'
            }
        ]
    }
    mock_anthropic_resp.raise_for_status = MagicMock()

    with patch("httpx.AsyncClient.post", new_callable=AsyncMock) as mock_post:
        mock_post.return_value = mock_anthropic_resp
        res = await anthropic_client.generate_json("sys", "usr")
        assert res["reasoning"] == "Anthropic plan"
        assert mock_post.call_args[1]["headers"]["x-api-key"] == "fake-anthropic-key"

    model_client = AIClient(
        api_key="fake-key",
        api_url="http://localhost:11434/v1",
        model="llama3.2",
    )
    with patch("httpx.AsyncClient.post", new_callable=AsyncMock) as mock_post:
        mock_post.return_value = mock_resp
        await model_client.generate_json("sys", "usr")
        assert mock_post.call_args[1]["json"]["model"] == "llama3.2"


@pytest.mark.asyncio
async def test_ai_generate_plan_preview_arbitrary_duration():
    """Test AI adaptive scheduling plan generation for arbitrary durations (e.g. 28 days / 1 month)."""
    from app.services.auth_service import get_current_athlete
    from app.models.athlete import Athlete

    custom_start = datetime(2026, 3, 1, 0, 0, 0, tzinfo=timezone.utc)
    mock_athlete = mock_obj(id=athlete_id, spec=Athlete)
    async with mock_app() as client:
        app.dependency_overrides[get_current_athlete] = lambda: mock_athlete
        with patch("app.api.routers.ai.generate_adaptive_plan", new_callable=AsyncMock) as mock_gen:
            mock_gen.return_value = {
                "athlete_id": str(athlete_id),
                "start_date": custom_start.isoformat(),
                "duration_days": 28,
                "reasoning": "4-week periodized mesocycle",
                "workouts": [
                    {
                        "day_offset": i,
                        "planned_date": (custom_start + timedelta(days=i)).isoformat(),
                        "name": f"Workout Day {i}",
                        "sport_type": "Ride",
                        "duration_min": 60,
                    }
                    for i in range(28)
                ],
            }

            url = f"/myactivities/ai/generate-plan?start_date={quote(custom_start.isoformat())}&duration_days=28"
            res = await client.post(url)
            assert res.status_code == 200
            data = res.json()
            assert data["duration_days"] == 28
            assert len(data["workouts"]) == 28
            assert data["workouts"][27]["name"] == "Workout Day 27"


@pytest.mark.asyncio
async def test_ai_confirm_plan_multi_week():
    """Test confirming a multi-week plan."""
    from app.services.auth_service import get_current_athlete
    from app.models.athlete import Athlete

    custom_start = datetime(2026, 3, 1, 0, 0, 0, tzinfo=timezone.utc)
    mock_athlete = mock_obj(id=athlete_id, spec=Athlete)
    async with mock_app() as client:
        app.dependency_overrides[get_current_athlete] = lambda: mock_athlete
        with patch("app.api.routers.ai.confirm_adaptive_plan", new_callable=AsyncMock) as mock_confirm:
            plan_id = uuid.uuid4()
            mock_plan = mock_obj(id=plan_id, status="confirmed")
            mock_confirm.return_value = mock_plan

            payload = {
                "start_date": custom_start.isoformat(),
                "duration_days": 14,
                "reasoning": "Two-week block",
                "workouts": [
                    {
                        "day_offset": i,
                        "planned_date": (custom_start + timedelta(days=i)).isoformat(),
                        "name": f"Session {i}",
                        "sport_type": "Run",
                        "duration_min": 45,
                    }
                    for i in range(14)
                ],
            }

            res = await client.post("/myactivities/ai/confirm-plan", json=payload)
            assert res.status_code == 201
            assert res.json()["plan_id"] == str(plan_id)
            assert res.json()["status"] == "confirmed"


@pytest.mark.asyncio
async def test_ai_fallback_custom_durations():
    """Test AIClient fallback generation for 7 days and 28 days."""
    from app.ai.client import AIClient
    client = AIClient(api_url="")

    # 7-day test
    res_7 = await client.generate_json("System", "Generate 7-day schedule")
    assert len(res_7["workouts"]) == 7
    assert res_7["workouts"][0]["day_offset"] == 0
    assert res_7["workouts"][6]["day_offset"] == 6

    # 28-day test
    res_28 = await client.generate_json("System", "Duration: 28 days schedule")
    assert len(res_28["workouts"]) == 28
    assert res_28["workouts"][0]["day_offset"] == 0
    assert res_28["workouts"][27]["day_offset"] == 27
    assert res_28["workouts"][27]["plan_metadata"]["week_number"] == 4
    assert res_28["workouts"][27]["plan_metadata"]["is_deload"] is True


@pytest.mark.asyncio
async def test_ai_weekly_recap_with_duration():
    """Test AI recap with custom duration."""
    from app.services.auth_service import get_current_athlete
    from app.models.athlete import Athlete

    mock_athlete = mock_obj(id=athlete_id, spec=Athlete)
    async with mock_app() as client:
        app.dependency_overrides[get_current_athlete] = lambda: mock_athlete
        with patch("app.api.routers.ai.generate_weekly_recap", new_callable=AsyncMock) as mock_recap:
            mock_recap.return_value = {
                "athlete_id": str(athlete_id),
                "start_date": week_start.isoformat(),
                "duration_days": 14,
                "planned_sessions": 10,
                "completed_sessions": 8,
                "compliance_rate": 80.0,
                "total_completed_hours": 12.0,
                "summary": "Completed 8 sessions.",
            }

            url = f"/myactivities/ai/weekly-recap?week_start={quote(week_start.isoformat())}&duration_days=14"
            res = await client.get(url)
            assert res.status_code == 200
            assert res.json()["duration_days"] == 14
            assert res.json()["compliance_rate"] == 80.0


@pytest.mark.asyncio
async def test_ai_generate_and_confirm_plan_authenticated_self():
    """Test generating and confirming a plan using JWT authentication without athlete_id."""
    from app.services.auth_service import get_current_athlete
    from app.models.athlete import Athlete

    mock_athlete = mock_obj(id=athlete_id, spec=Athlete)

    async with mock_app() as client:
        app.dependency_overrides[get_current_athlete] = lambda: mock_athlete
        with patch("app.api.routers.ai.generate_adaptive_plan", new_callable=AsyncMock) as mock_gen, \
             patch("app.api.routers.ai.confirm_adaptive_plan", new_callable=AsyncMock) as mock_confirm:

            mock_gen.return_value = {
                "athlete_id": str(athlete_id),
                "start_date": week_start.isoformat(),
                "duration_days": 7,
                "reasoning": "Self-service plan",
                "workouts": [],
            }
            plan_id = uuid.uuid4()
            mock_confirm.return_value = mock_obj(id=plan_id, status="confirmed")

            # 1. Generate without athlete_id in URL
            gen_url = f"/myactivities/ai/generate-plan?start_date={quote(week_start.isoformat())}"
            res_gen = await client.post(gen_url, headers={"Authorization": "Bearer mock_token"})
            assert res_gen.status_code == 200
            assert res_gen.json()["athlete_id"] == str(athlete_id)

            # 2. Confirm without athlete_id in body
            conf_payload = {
                "start_date": week_start.isoformat(),
                "workouts": [],
            }
            res_conf = await client.post("/myactivities/ai/confirm-plan", json=conf_payload, headers={"Authorization": "Bearer mock_token"})
            assert res_conf.status_code == 201
            assert res_conf.json()["plan_id"] == str(plan_id)


@pytest.mark.asyncio
async def test_ai_plan_honors_preferences_and_sports():
    """Verify that AI plan generation strictly honors athlete preferred sports, rest days, and volume."""
    from app.ai.planner_service import generate_adaptive_plan

    # Monday start date (2026-03-02 was a Monday)
    monday_start = datetime(2026, 3, 2, 0, 0, 0, tzinfo=timezone.utc)
    mock_prefs = mock_obj(
        max_days_per_week=5,
        rest_day_preference=["Monday", "Friday"],
        split_notes="Targeting sub-40min 10k",
        sport_targets={},
    )
    mock_athlete = mock_obj(
        id=athlete_id,
        name="Runner Alex",
        preferred_sports=["Run"],
        weekly_training_hours=7.0,
        training_preferences=mock_prefs,
        ftp=None,
        threshold_pace=4.2,
        weight=68.0,
        max_hr=195,
        lthr=174,
    )

    mock_db = AsyncMock()
    mock_db.execute.return_value = MagicMock(scalar_one_or_none=MagicMock(return_value=mock_athlete))

    with patch.dict("os.environ", {"AI_API_KEY": "", "AI_API_URL": ""}, clear=True):
        plan = await generate_adaptive_plan(
            mock_db,
            athlete_id,
            start_date=monday_start,
            duration_days=7,
            user_prompt="Focus on 10k interval pace",
        )

    assert len(plan["workouts"]) == 7

    # Day 0 (Monday) should be rest day
    assert plan["workouts"][0]["sport_type"] == "Other"
    assert "Rest" in plan["workouts"][0]["name"]
    assert plan["workouts"][0]["duration_min"] == 0

    # Day 4 (Friday) should be rest day
    assert plan["workouts"][4]["sport_type"] == "Other"
    assert "Rest" in plan["workouts"][4]["name"]
    assert plan["workouts"][4]["duration_min"] == 0

    # Active days MUST all be 'Run' (since preferred_sports=['Run'])
    active_workouts = [w for w in plan["workouts"] if w["duration_min"] > 0]
    assert len(active_workouts) == 5  # Exactly 5 active days (max_days=5, 2 rest days)
    for w in active_workouts:
        assert w["sport_type"] == "Run"
        assert w["sport_type"] != "Ride"

    # Volume should sum close to 7 hours = 420 minutes (±15%)
    total_minutes = sum(w["duration_min"] for w in active_workouts)
    assert 350 <= total_minutes <= 490

    # Reasoning incorporates athlete preferences
    assert "Run" in plan["reasoning"]


@pytest.mark.asyncio
async def test_ai_plan_guardrails_sanitize_rogue_sports():
    """Verify that planner_service guardrails catch rogue sports and enforce rest days even if LLM outputs Ride."""
    from app.ai.planner_service import generate_adaptive_plan

    monday_start = datetime(2026, 3, 2, 0, 0, 0, tzinfo=timezone.utc)
    mock_prefs = mock_obj(
        max_days_per_week=6,
        rest_day_preference=["Friday"],
        split_notes="Strength and running only",
        sport_targets={},
    )
    mock_athlete = mock_obj(
        id=athlete_id,
        name="Hybrid Athlete",
        preferred_sports=["Run", "WeightTraining"],
        weekly_training_hours=6.0,
        training_preferences=mock_prefs,
        ftp=None,
        threshold_pace=None,
        weight=75.0,
        max_hr=None,
        lthr=None,
    )

    mock_db = AsyncMock()
    mock_db.execute.return_value = MagicMock(scalar_one_or_none=MagicMock(return_value=mock_athlete))

    # Simulate an LLM that ignored instructions and produced "Ride" sessions
    rogue_ai_output = {
        "reasoning": "Rogue plan with bike rides",
        "workouts": [
            {"day_offset": 0, "name": "Long Ride", "sport_type": "Ride", "target_duration_min": 90, "target_intensity": 70},
            {"day_offset": 1, "name": "Run Intervals", "sport_type": "Run", "target_duration_min": 60, "target_intensity": 80},
            {"day_offset": 2, "name": "Recovery Ride", "sport_type": "Ride", "target_duration_min": 45, "target_intensity": 60},
            {"day_offset": 3, "name": "Heavy Lift", "sport_type": "WeightTraining", "target_duration_min": 60, "target_intensity": 85},
            {"day_offset": 4, "name": "Friday Big Ride", "sport_type": "Ride", "target_duration_min": 120, "target_intensity": 80},  # Should be forced to rest!
            {"day_offset": 5, "name": "Weekend Bike Tour", "sport_type": "Ride", "target_duration_min": 100, "target_intensity": 75},
            {"day_offset": 6, "name": "Mobility Lift", "sport_type": "WeightTraining", "target_duration_min": 45, "target_intensity": 60},
        ],
    }

    with patch("app.ai.planner_service.AIClient.generate_json", new_callable=AsyncMock) as mock_llm:
        mock_llm.return_value = rogue_ai_output
        plan = await generate_adaptive_plan(
            mock_db,
            athlete_id,
            start_date=monday_start,
            duration_days=7,
        )

    assert len(plan["workouts"]) == 7

    # Friday (Day 4) must be converted to rest despite LLM outputting 120m Friday Big Ride
    friday = plan["workouts"][4]
    assert friday["sport_type"] == "Other"
    assert friday["name"] == "Rest & Recovery"
    assert friday["duration_min"] == 0

    # NO workout may have sport_type "Ride"
    for w in plan["workouts"]:
        assert w["sport_type"] != "Ride", f"Rogue sport was not sanitized: {w}"
        if w["duration_min"] > 0:
            assert w["sport_type"] in ["Run", "WeightTraining"]


@pytest.mark.asyncio
async def test_ai_remove_specific_workout_and_replace_existing():
    """Verify AI coach can remove specific planned workouts and replace existing ones without duplicating."""
    from app.ai.planner_service import generate_adaptive_plan, confirm_adaptive_plan
    from app.models.activities import ActivityStatus

    monday_start = datetime(2026, 3, 2, 0, 0, 0, tzinfo=timezone.utc)
    wednesday_dt = monday_start + timedelta(days=2)
    mon_id = uuid.uuid4()
    wed_id = uuid.uuid4()

    existing_mon = mock_obj(
        id=mon_id,
        name="Easy Run",
        sport_type="Run",
        planned_date=monday_start,
        duration_min=40,
        status=ActivityStatus.planned,
    )
    existing_wed = mock_obj(
        id=wed_id,
        name="Tempo Run",
        sport_type="Run",
        planned_date=wednesday_dt,
        duration_min=50,
        status=ActivityStatus.planned,
    )

    mock_prefs = mock_obj(
        max_days_per_week=6,
        rest_day_preference=[],
        split_notes="",
        sport_targets={},
    )
    mock_athlete = mock_obj(
        id=athlete_id,
        name="Alex",
        preferred_sports=["Run"],
        weekly_training_hours=5.0,
        training_preferences=mock_prefs,
        ftp=None,
        threshold_pace=None,
        weight=70.0,
        max_hr=None,
        lthr=None,
    )

    def make_db():
        db = AsyncMock()
        # 1st execute: Athlete query -> scalar_one_or_none
        # 2nd execute (inside calculate_athlete_training_load): activities -> scalars().all() = []
        # 3rd execute: existing_planned -> scalars().all() = [existing_mon, existing_wed]
        res_athlete = MagicMock(scalar_one_or_none=MagicMock(return_value=mock_athlete))
        res_load = MagicMock(scalars=MagicMock(return_value=MagicMock(all=MagicMock(return_value=[]))))
        res_existing = MagicMock(scalars=MagicMock(return_value=MagicMock(all=MagicMock(return_value=[existing_mon, existing_wed]))))
        db.execute.side_effect = [res_athlete, res_load, res_existing]
        return db

    # 1. Remove only Wednesday's workout (including wording with "plan" / "planned")
    with patch.dict("os.environ", {"AI_API_KEY": "", "AI_API_URL": ""}, clear=True):
        remove_plan = await generate_adaptive_plan(
            make_db(),
            athlete_id,
            start_date=monday_start,
            duration_days=7,
            user_prompt="Remove Wednesday's workout from my plan",
        )

    assert remove_plan["workouts"] == []
    assert remove_plan["remove_workout_ids"] == [str(wed_id)]
    assert len(remove_plan["removed_workouts"]) == 1
    assert remove_plan["removed_workouts"][0]["name"] == "Tempo Run"

    # 2. Change/regenerate this week's workouts -> existing overlapping planned workouts are marked for removal
    with patch.dict("os.environ", {"AI_API_KEY": "", "AI_API_URL": ""}, clear=True):
        replace_plan = await generate_adaptive_plan(
            make_db(),
            athlete_id,
            start_date=monday_start,
            duration_days=7,
            user_prompt="Change this week to easy aerobic runs",
        )

    assert len(replace_plan["workouts"]) == 7
    assert set(replace_plan["remove_workout_ids"]) == {str(mon_id), str(wed_id)}

    # 3. Confirming removal-only plan executes delete and commits without adding workouts
    confirm_db = AsyncMock()
    confirm_db.add = MagicMock()
    await confirm_adaptive_plan(
        confirm_db,
        athlete_id,
        {
            "start_date": monday_start.isoformat(),
            "duration_days": 7,
            "reasoning": "Removed Wednesday workout",
            "remove_workout_ids": [str(wed_id)],
            "workouts": [],
        },
    )
    assert confirm_db.execute.await_count == 1
    confirm_db.commit.assert_awaited_once()


@pytest.mark.asyncio
async def test_ai_dynamic_add_and_two_workouts_per_day():
    """Verify AI coach can dynamically add a gym session on Monday or two workouts on one day without rewriting the week."""
    from app.ai.planner_service import generate_adaptive_plan
    from app.models.activities import ActivityStatus

    monday_start = datetime(2026, 3, 2, 0, 0, 0, tzinfo=timezone.utc)
    mon_id = uuid.uuid4()
    wed_id = uuid.uuid4()

    existing_mon = mock_obj(
        id=mon_id,
        name="Easy Run",
        sport_type="Run",
        planned_date=monday_start,
        duration_min=40,
        status=ActivityStatus.planned,
    )
    existing_wed = mock_obj(
        id=wed_id,
        name="Tempo Run",
        sport_type="Run",
        planned_date=monday_start + timedelta(days=2),
        duration_min=50,
        status=ActivityStatus.planned,
    )

    mock_prefs = mock_obj(
        max_days_per_week=6,
        rest_day_preference=["Monday"],
        split_notes="",
        sport_targets={},
    )
    mock_athlete = mock_obj(
        id=athlete_id,
        name="Alex",
        preferred_sports=["Run", "Ride"],
        weekly_training_hours=6.0,
        training_preferences=mock_prefs,
        ftp=None,
        threshold_pace=None,
        weight=70.0,
        max_hr=None,
        lthr=None,
    )

    def make_db():
        db = AsyncMock()
        res_athlete = MagicMock(scalar_one_or_none=MagicMock(return_value=mock_athlete))
        res_load = MagicMock(scalars=MagicMock(return_value=MagicMock(all=MagicMock(return_value=[]))))
        res_existing = MagicMock(scalars=MagicMock(return_value=MagicMock(all=MagicMock(return_value=[existing_mon, existing_wed]))))
        db.execute.side_effect = [res_athlete, res_load, res_existing]
        return db

    # 1. Add gym session on Monday -> only 1 WeightTraining workout on Monday, 0 removals
    with patch.dict("os.environ", {"AI_API_KEY": "", "AI_API_URL": ""}, clear=True):
        add_gym_plan = await generate_adaptive_plan(
            make_db(),
            athlete_id,
            start_date=monday_start,
            duration_days=7,
            user_prompt="Add a gym session for Monday",
        )

    assert len(add_gym_plan["workouts"]) == 1
    assert add_gym_plan["workouts"][0]["day_offset"] == 0
    assert add_gym_plan["workouts"][0]["sport_type"] == "WeightTraining"
    assert add_gym_plan["remove_workout_ids"] == []

    # 2. Ask for two workouts on Tuesday -> 2 workouts on Tuesday, 0 removals
    with patch.dict("os.environ", {"AI_API_KEY": "", "AI_API_URL": ""}, clear=True):
        two_a_day_plan = await generate_adaptive_plan(
            make_db(),
            athlete_id,
            start_date=monday_start,
            duration_days=7,
            user_prompt="Add two workouts on Tuesday",
        )

    assert len(two_a_day_plan["workouts"]) == 2
    assert all(w["day_offset"] == 1 for w in two_a_day_plan["workouts"])
    assert two_a_day_plan["remove_workout_ids"] == []

    # 3. Targeted swap on Monday only -> replaces Monday only, leaves Wednesday alone
    with patch.dict("os.environ", {"AI_API_KEY": "", "AI_API_URL": ""}, clear=True):
        swap_mon_plan = await generate_adaptive_plan(
            make_db(),
            athlete_id,
            start_date=monday_start,
            duration_days=7,
            user_prompt="Change Monday's workout to a swim",
        )

    assert len(swap_mon_plan["workouts"]) == 1
    assert swap_mon_plan["workouts"][0]["day_offset"] == 0
    assert swap_mon_plan["workouts"][0]["sport_type"] == "Swim"
    assert swap_mon_plan["remove_workout_ids"] == [str(mon_id)]


@pytest.mark.asyncio
async def test_ai_prompt_sports_override_preferred_sports():
    """Verify explicit sports in user_prompt (e.g. gym push/pull/legs + running) override default preferred_sports."""
    from app.ai.planner_service import generate_adaptive_plan

    monday_start = datetime(2026, 3, 2, 0, 0, 0, tzinfo=timezone.utc)
    mock_prefs = mock_obj(
        max_days_per_week=6,
        rest_day_preference=[],
        split_notes="",
        sport_targets={},
    )
    mock_athlete = mock_obj(
        id=athlete_id,
        name="Alex",
        preferred_sports=["Run", "Ride"],
        weekly_training_hours=6.0,
        training_preferences=mock_prefs,
        ftp=None,
        threshold_pace=None,
        weight=70.0,
        max_hr=None,
        lthr=None,
    )

    db = AsyncMock()
    db.execute.side_effect = [
        MagicMock(scalar_one_or_none=MagicMock(return_value=mock_athlete)),
        MagicMock(scalars=MagicMock(return_value=MagicMock(all=MagicMock(return_value=[])))),
        MagicMock(scalars=MagicMock(return_value=MagicMock(all=MagicMock(return_value=[])))),
    ]

    with patch.dict("os.environ", {"AI_API_KEY": "", "AI_API_URL": ""}, clear=True):
        plan = await generate_adaptive_plan(
            db,
            athlete_id,
            start_date=monday_start,
            duration_days=14,
            user_prompt="create me 2 week workouts prioritizing gym on push pull legs and then running",
        )

    assert len(plan["workouts"]) == 14
    active_sports = {w["sport_type"] for w in plan["workouts"] if w["duration_min"] > 0}
    assert active_sports == {"WeightTraining", "Run"}
    gym_names = [w["name"] for w in plan["workouts"] if w["sport_type"] == "WeightTraining"]
    assert any("Push" in n for n in gym_names)
    assert any("Pull" in n for n in gym_names)
    assert any("Legs" in n for n in gym_names)


@pytest.mark.asyncio
async def test_ai_compact_llm_output_normalizes_plan_metadata():
    """Verify compact LLM JSON fields (warmup/main/cooldown/note) normalize into full UI plan_metadata."""
    from app.ai.planner_service import generate_adaptive_plan

    monday_start = datetime(2026, 3, 2, 0, 0, 0, tzinfo=timezone.utc)
    mock_prefs = mock_obj(max_days_per_week=6, rest_day_preference=[], split_notes="", sport_targets={})
    mock_athlete = mock_obj(
        id=athlete_id,
        name="Alex",
        preferred_sports=["Run", "Ride"],
        weekly_training_hours=6.0,
        training_preferences=mock_prefs,
        ftp=None,
        threshold_pace=None,
        weight=70.0,
        max_hr=None,
        lthr=None,
    )
    db = AsyncMock()
    db.execute.side_effect = [
        MagicMock(scalar_one_or_none=MagicMock(return_value=mock_athlete)),
        MagicMock(scalars=MagicMock(return_value=MagicMock(all=MagicMock(return_value=[])))),
        MagicMock(scalars=MagicMock(return_value=MagicMock(all=MagicMock(return_value=[])))),
    ]

    compact_llm_output = {
        "reasoning": "Push/Pull/Legs + Run plan.",
        "remove_workout_ids": [],
        "workouts": [
            {
                "day_offset": 0,
                "name": "Push Day Strength",
                "sport_type": "Gym",
                "duration_min": 50,
                "distance_m": None,
                "intensity": 78,
                "warmup": "10m shoulder mobility",
                "main": "4x8m Bench, OHP, Dips",
                "cooldown": "5m upper stretch",
                "note": "Upper push hypertrophy",
            }
        ],
    }

    with patch("app.ai.planner_service.AIClient.generate_json", new_callable=AsyncMock) as mock_llm:
        mock_llm.return_value = compact_llm_output
        plan = await generate_adaptive_plan(
            db,
            athlete_id,
            start_date=monday_start,
            duration_days=7,
            user_prompt="Add a gym push session on Monday",
        )

    assert len(plan["workouts"]) == 1
    w = plan["workouts"][0]
    assert w["sport_type"] == "WeightTraining"
    meta = w["plan_metadata"]
    assert meta["reasoning"] == "Upper push hypertrophy"
    assert meta["structure"]["warmup"]["description"] == "10m shoulder mobility"
    assert meta["structure"]["main_set"][0]["intervals"] == 4
    assert meta["structure"]["main_set"][0]["duration_min"] == 8
    assert meta["structure"]["cooldown"]["description"] == "5m upper stretch"


@pytest.mark.asyncio
async def test_ai_qa_mode_and_chat_history_draft_body():
    """Verify pure coaching questions return mode='chat' and /generate-plan accepts chat_history + draft_plan."""
    from app.ai.planner_service import generate_adaptive_plan

    monday_start = datetime(2026, 3, 2, 0, 0, 0, tzinfo=timezone.utc)
    mock_prefs = mock_obj(max_days_per_week=6, rest_day_preference=[], split_notes="", sport_targets={})
    mock_athlete = mock_obj(
        id=athlete_id,
        name="Alex",
        preferred_sports=["Run", "Ride"],
        weekly_training_hours=6.0,
        training_preferences=mock_prefs,
        ftp=None,
        threshold_pace=None,
        weight=70.0,
        max_hr=None,
        lthr=None,
    )
    db = AsyncMock()
    db.execute.side_effect = [
        MagicMock(scalar_one_or_none=MagicMock(return_value=mock_athlete)),
        MagicMock(scalars=MagicMock(return_value=MagicMock(all=MagicMock(return_value=[])))),
        MagicMock(scalars=MagicMock(return_value=MagicMock(all=MagicMock(return_value=[])))),
    ]

    with patch.dict("os.environ", {"AI_API_KEY": "", "AI_API_URL": ""}, clear=True):
        qa_res = await generate_adaptive_plan(
            db,
            athlete_id,
            start_date=monday_start,
            duration_days=7,
            user_prompt="Am I overtraining right now?",
        )

    assert qa_res["mode"] == "chat"
    assert qa_res["workouts"] == []
    assert "28 days" in qa_res["reasoning"]

    from app.services.auth_service import get_current_athlete
    from app.models.athlete import Athlete

    mock_athlete = mock_obj(id=athlete_id, spec=Athlete)
    async with mock_app() as client:
        app.dependency_overrides[get_current_athlete] = lambda: mock_athlete
        with patch("app.api.routers.ai.generate_adaptive_plan", new_callable=AsyncMock) as mock_gen:
            mock_gen.return_value = {"athlete_id": str(athlete_id), "mode": "plan", "workouts": []}
            res = await client.post(
                f"/myactivities/ai/generate-plan?start_date={quote(monday_start.isoformat())}&user_prompt=Shorten+Wednesday",
                json={
                    "chat_history": [{"role": "user", "content": "Plan this week"}],
                    "draft_plan": {"workouts": [{"day_offset": 2, "name": "Tempo Run", "sport_type": "Run", "duration_min": 50}]},
                },
            )
            assert res.status_code == 200
            assert "chat_history" in mock_gen.call_args.kwargs
            assert "draft_plan" in mock_gen.call_args.kwargs


@pytest.mark.asyncio
async def test_ai_parallel_multiweek_interleave_and_backup_model():
    """Verify parallel 14-day generation, interleaving safety net, and AIClient backup model fallback."""
    from app.ai.planner_service import generate_adaptive_plan, _interleave_clumped_workouts, _has_sport_clump
    from app.ai.client import AIClient

    # 1. Deterministic interleaving breaks up Push, Pull, Legs, Run, Run, Run
    clumped = [
        {"day_offset": 0, "planned_date": "2026-03-02T00:00:00+00:00", "name": "Push", "sport_type": "WeightTraining", "duration_min": 50},
        {"day_offset": 1, "planned_date": "2026-03-03T00:00:00+00:00", "name": "Pull", "sport_type": "WeightTraining", "duration_min": 50},
        {"day_offset": 2, "planned_date": "2026-03-04T00:00:00+00:00", "name": "Legs", "sport_type": "WeightTraining", "duration_min": 50},
        {"day_offset": 3, "planned_date": "2026-03-05T00:00:00+00:00", "name": "Run 1", "sport_type": "Run", "duration_min": 45},
        {"day_offset": 4, "planned_date": "2026-03-06T00:00:00+00:00", "name": "Run 2", "sport_type": "Run", "duration_min": 45},
        {"day_offset": 5, "planned_date": "2026-03-07T00:00:00+00:00", "name": "Run 3", "sport_type": "Run", "duration_min": 60},
    ]
    assert _has_sport_clump(clumped) is True
    fixed = _interleave_clumped_workouts(clumped)
    assert _has_sport_clump(fixed) is False
    assert [w["day_offset"] for w in fixed] == [0, 1, 2, 3, 4, 5]

    # 2. Parallel 14-day chunking calls generate_json twice (Week 1 + Week 2)
    monday_start = datetime(2026, 3, 2, 0, 0, 0, tzinfo=timezone.utc)
    mock_prefs = mock_obj(max_days_per_week=6, rest_day_preference=[], split_notes="", sport_targets={})
    mock_athlete = mock_obj(
        id=athlete_id,
        name="Alex",
        preferred_sports=["Run", "Ride"],
        weekly_training_hours=6.0,
        training_preferences=mock_prefs,
        ftp=None,
        threshold_pace=None,
        weight=70.0,
        max_hr=None,
        lthr=None,
    )
    db = AsyncMock()
    db.execute.side_effect = [
        MagicMock(scalar_one_or_none=MagicMock(return_value=mock_athlete)),
        MagicMock(scalars=MagicMock(return_value=MagicMock(all=MagicMock(return_value=[])))),
        MagicMock(scalars=MagicMock(return_value=MagicMock(all=MagicMock(return_value=[])))),
    ]

    def fake_week_output(sys_p, usr_p, timeout=35.0):
        return {
            "mode": "plan",
            "reasoning": "Week block",
            "remove_workout_ids": [],
            "workouts": [
                {
                    "day_offset": d,
                    "name": "Push" if d % 2 == 0 else "Easy Run",
                    "sport_type": "WeightTraining" if d % 2 == 0 else "Run",
                    "duration_min": 45,
                }
                for d in range(7)
            ],
        }

    with patch("app.ai.planner_service.AIClient.generate_json", side_effect=fake_week_output) as mock_gen_json:
        plan_14 = await generate_adaptive_plan(
            db,
            athlete_id,
            start_date=monday_start,
            duration_days=14,
            user_prompt="Create 2 weeks of gym and running",
        )
    assert mock_gen_json.call_count == 2
    assert len(plan_14["workouts"]) == 14
    assert [w["day_offset"] for w in plan_14["workouts"]] == list(range(14))

    # 3. Backup model routing when primary raises
    client = AIClient(api_key="k", api_url="http://localhost:11434/v1", model="slow-model", backup_model="fast-model")
    with patch.object(client, "_call_provider", new_callable=AsyncMock) as mock_call:
        mock_call.side_effect = [RuntimeError("timeout"), {"reasoning": "Backup OK", "workouts": []}]
        res = await client.generate_json("sys", "usr")
        assert res["reasoning"] == "Backup OK"
        assert mock_call.call_count == 2
        assert mock_call.call_args_list[1][0][2] == "fast-model"


@pytest.mark.asyncio
async def test_ai_draft_preserves_sports_and_targeted_easy_run_template():
    """Verify draft refinement preserves draft sports and targeted easy run selects Easy template."""
    from app.ai.planner_service import generate_adaptive_plan
    from app.ai.client import AIClient

    monday_start = datetime(2026, 3, 2, 0, 0, 0, tzinfo=timezone.utc)
    mock_prefs = mock_obj(max_days_per_week=6, rest_day_preference=[], split_notes="", sport_targets={})
    mock_athlete = mock_obj(
        id=athlete_id,
        name="Alex",
        preferred_sports=["Run", "Ride"],
        weekly_training_hours=6.0,
        training_preferences=mock_prefs,
        ftp=None,
        threshold_pace=None,
        weight=70.0,
        max_hr=None,
        lthr=None,
    )
    db = AsyncMock()
    db.execute.side_effect = [
        MagicMock(scalar_one_or_none=MagicMock(return_value=mock_athlete)),
        MagicMock(scalars=MagicMock(return_value=MagicMock(all=MagicMock(return_value=[])))),
        MagicMock(scalars=MagicMock(return_value=MagicMock(all=MagicMock(return_value=[])))),
    ]

    draft = {
        "workouts": [
            {"day_offset": 0, "name": "Push Day", "sport_type": "WeightTraining", "duration_min": 50},
            {"day_offset": 1, "name": "Easy Run", "sport_type": "Run", "duration_min": 40},
            {"day_offset": 2, "name": "Pull Day", "sport_type": "WeightTraining", "duration_min": 50},
        ]
    }
    llm_edited = {
        "mode": "plan",
        "reasoning": "Shortened Wednesday Pull Day.",
        "remove_workout_ids": [],
        "workouts": [
            {"day_offset": 0, "name": "Push Day", "sport_type": "WeightTraining", "duration_min": 50},
            {"day_offset": 1, "name": "Easy Run", "sport_type": "Run", "duration_min": 40},
            {"day_offset": 2, "name": "Pull Day", "sport_type": "WeightTraining", "duration_min": 30},
        ],
    }

    with patch("app.ai.planner_service.AIClient.generate_json", new_callable=AsyncMock) as mock_gen:
        mock_gen.return_value = llm_edited
        refined = await generate_adaptive_plan(
            db,
            athlete_id,
            start_date=monday_start,
            duration_days=7,
            user_prompt="Make Wednesday shorter (30 min)",
            draft_plan=draft,
        )

    assert refined["workouts"][2]["sport_type"] == "WeightTraining"
    assert refined["workouts"][2]["duration_min"] == 30

    # Targeted easy run template selection in fallback
    fb = AIClient(api_url="")
    easy_res = await fb.generate_json(
        "sys",
        f"Preferred Sports: ['Run', 'Ride']\nAthlete Request / Chat Prompt: Change Thursday's workout to a 40 min easy run\nPlan start date: {monday_start.isoformat()}\nDuration: 7 days",
    )
    assert len(easy_res["workouts"]) == 1
    assert "Easy" in easy_res["workouts"][0]["name"]
    assert easy_res["workouts"][0]["target_duration_min"] == 40


@pytest.mark.asyncio
async def test_strava_force_sync_omits_after_for_latest_activities():
    """Verify force=True omits `after` so Strava returns the newest activities first."""
    from app.services.strava_sync_service import sync_athlete_activities
    from app.core.security import encrypt_secret

    mock_athlete = mock_obj(
        id=athlete_id,
        access_token=encrypt_secret("strava-tok"),
        refresh_token=encrypt_secret("strava-ref"),
        token_expires_at=datetime.now(timezone.utc) + timedelta(hours=1),
        last_synced_at=datetime(2026, 1, 1, tzinfo=timezone.utc),
    )
    db = AsyncMock()
    db.execute.return_value = MagicMock(scalar_one_or_none=MagicMock(return_value=mock_athlete))

    with patch("app.services.strava_sync_service.StravaClient") as mock_client_cls:
        instance = mock_client_cls.return_value
        instance.get_activities = AsyncMock(return_value=[])
        instance.client = AsyncMock()
        instance.client.aclose = AsyncMock()

        res = await sync_athlete_activities(str(athlete_id), db, force=True, limit=50)
        assert res["processed"] == 0
        instance.get_activities.assert_awaited_once_with(after=None, per_page=50)


@pytest.mark.asyncio
async def test_strava_sync_ignores_duplicate_external_filenames_and_maps_virtualride():
    """Verify Strava activities with identical external_id filenames do not collide and VirtualRide maps to ride."""
    from app.services.strava_sync_service import sync_athlete_activities, _map_strava_sport_type
    from app.core.security import encrypt_secret

    assert _map_strava_sport_type("virtualride") == "ride"
    assert _map_strava_sport_type("virtualrun") == "run"

    mock_athlete = mock_obj(
        id=athlete_id,
        access_token=encrypt_secret("strava-tok"),
        refresh_token=encrypt_secret("strava-ref"),
        token_expires_at=datetime.now(timezone.utc) + timedelta(hours=1),
        last_synced_at=None,
    )
    db = AsyncMock()
    db.begin_nested = MagicMock(return_value=AsyncMock())
    db.execute.side_effect = [
        MagicMock(scalar_one_or_none=MagicMock(return_value=mock_athlete)),
        MagicMock(scalar_one_or_none=MagicMock(return_value=None)),
        MagicMock(scalars=MagicMock(return_value=MagicMock(all=MagicMock(return_value=[])))),
        MagicMock(scalar_one_or_none=MagicMock(return_value=None)),
        MagicMock(scalars=MagicMock(return_value=MagicMock(all=MagicMock(return_value=[])))),
    ]
    added_objects = []
    db.add = lambda obj: added_objects.append(obj)

    sample_activities = [
        {
            "id": 1001,
            "external_id": "myActivityfile.fit",
            "name": "MyWhoosh 1",
            "type": "VirtualRide",
            "start_date_local": "2026-11-28T10:00:00Z",
            "moving_time": 2400,
            "distance": 20000.0,
        },
        {
            "id": 1002,
            "external_id": "myActivityfile.fit",
            "name": "MyWhoosh 2",
            "type": "VirtualRide",
            "start_date_local": "2026-11-27T10:00:00Z",
            "moving_time": 1800,
            "distance": 15000.0,
        },
    ]

    with patch("app.services.strava_sync_service.StravaClient") as mock_client_cls:
        instance = mock_client_cls.return_value
        instance.get_activities = AsyncMock(return_value=sample_activities)
        instance.client = AsyncMock()
        instance.client.aclose = AsyncMock()

        res = await sync_athlete_activities(str(athlete_id), db, force=True, limit=50)
        assert res["new"] == 2
        assert len(added_objects) == 2
        assert all(obj.external_id is None for obj in added_objects)
        assert all(obj.sport_type == "ride" for obj in added_objects)


@pytest.mark.asyncio
async def test_strava_sync_without_last_synced_at_and_concurrent_duplicate():
    """Verify force=False works without athlete.last_synced_at and IntegrityError duplicates are skipped."""
    from sqlalchemy.exc import IntegrityError
    from app.services.strava_sync_service import sync_athlete_activities
    from app.core.security import encrypt_secret

    athlete_id = uuid.uuid4()
    athlete_without_col = MagicMock(spec=["id", "access_token", "refresh_token", "token_expires_at"])
    athlete_without_col.id = athlete_id
    athlete_without_col.access_token = encrypt_secret("strava-tok")
    athlete_without_col.refresh_token = encrypt_secret("strava-ref")
    athlete_without_col.token_expires_at = datetime.now(timezone.utc) + timedelta(hours=1)

    latest_dt = datetime(2026, 11, 20, 12, 0, tzinfo=timezone.utc)
    db = AsyncMock()
    db.begin_nested = MagicMock(return_value=AsyncMock())
    db.flush.side_effect = IntegrityError("INSERT", {}, Exception("duplicate key"))
    db.execute.side_effect = [
        MagicMock(scalar_one_or_none=MagicMock(return_value=athlete_without_col)),
        MagicMock(scalar_one_or_none=MagicMock(return_value=latest_dt)),
        MagicMock(scalar_one_or_none=MagicMock(return_value=None)),
        MagicMock(scalars=MagicMock(return_value=MagicMock(all=MagicMock(return_value=[])))),
    ]

    with patch("app.services.strava_sync_service.StravaClient") as mock_client_cls:
        instance = mock_client_cls.return_value
        instance.get_activities = AsyncMock(
            return_value=[
                {
                    "id": 9999,
                    "name": "Concurrent Duplicate",
                    "type": "Run",
                    "start_date_local": "2026-11-29T10:00:00Z",
                    "moving_time": 1800,
                    "distance": 5000.0,
                }
            ]
        )
        instance.client = AsyncMock()
        instance.client.aclose = AsyncMock()

        res = await sync_athlete_activities(str(athlete_id), db, force=False, limit=50)
        assert instance.get_activities.await_args.kwargs["after"] == latest_dt
        assert res["new"] == 0
        assert res["skipped"] == 1
        assert res["processed"] == 1


@pytest.mark.asyncio
async def test_ai_plan_uses_recent_activities_and_drops_inactive_sports():
    """Verify AI planner prioritizes recent active sports (last 20 / 90d) and omits inactive sports like Ride."""
    from app.ai.planner_service import generate_adaptive_plan

    now = datetime.now(timezone.utc)
    monday_start = datetime(2026, 3, 2, 0, 0, 0, tzinfo=timezone.utc)
    mock_prefs = mock_obj(max_days_per_week=5, rest_day_preference=["Sunday"], split_notes="", sport_targets={})
    mock_athlete = mock_obj(
        id=athlete_id,
        name="Alex",
        preferred_sports=["Run", "Ride"],
        weekly_training_hours=5.0,
        training_preferences=mock_prefs,
        ftp=None,
        threshold_pace=None,
        weight=70.0,
        max_hr=None,
        lthr=None,
    )
    recent_completed = [
        mock_obj(
            sport_type="run",
            duration_min=45,
            distance_m=8000.0,
            actual_date=now - timedelta(days=3),
            metrics=None,
        ),
        mock_obj(
            sport_type="Padel",
            duration_min=60,
            distance_m=None,
            actual_date=now - timedelta(days=7),
            metrics=None,
        ),
    ]
    db = AsyncMock()
    db.execute.side_effect = [
        MagicMock(scalar_one_or_none=MagicMock(return_value=mock_athlete)),
        MagicMock(scalars=MagicMock(return_value=MagicMock(all=MagicMock(return_value=recent_completed)))),
        MagicMock(scalars=MagicMock(return_value=MagicMock(all=MagicMock(return_value=[])))),
    ]

    with patch("app.ai.planner_service.AIClient.generate_json", new_callable=AsyncMock) as mock_llm:
        mock_llm.return_value = {
            "reasoning": "Run + Padel week.",
            "workouts": [
                {"day_offset": 0, "name": "Easy Run", "sport_type": "Run", "duration_min": 40, "intensity": 65},
                {"day_offset": 2, "name": "Padel Match", "sport_type": "Padel", "duration_min": 60, "intensity": 75},
            ],
        }
        plan = await generate_adaptive_plan(db, athlete_id, monday_start, duration_days=7, user_prompt="Plan my week")

        assert mock_llm.called
        sys_p, user_p = mock_llm.call_args.args[:2]
        assert "Run" in sys_p and "Padel" in sys_p
        assert "Ride" not in user_p.split("Recent Active Sports")[1].splitlines()[0]
        assert {w["sport_type"] for w in plan["workouts"]} == {"Run", "Padel"}


@pytest.mark.asyncio
async def test_training_load_computes_ctl_atl_tsb():
    """Verify calculate_athlete_training_load computes non-zero CTL, ATL, TSB, and form_status."""
    from app.ai.load_analysis_service import calculate_athlete_training_load

    now = datetime.now(timezone.utc)
    completed = [
        mock_obj(
            sport_type="run",
            duration_min=60,
            distance_m=10000.0,
            intensity=80.0,
            actual_date=now - timedelta(days=d),
            metrics=None,
        )
        for d in (0, 2, 5, 10, 14, 21)
    ]
    db = AsyncMock()
    db.execute.return_value = MagicMock(
        scalars=MagicMock(return_value=MagicMock(all=MagicMock(return_value=completed)))
    )

    summary = await calculate_athlete_training_load(db, athlete_id, days_back=28)
    assert summary["ctl"] > 0
    assert summary["atl"] > 0
    assert isinstance(summary["tsb"], float)
    assert summary["form_status"] in {"Fresh", "Optimal", "Fatigued"}
    assert len(summary["weekly_series"]) == 8
    assert len(summary["pmc_series"]) == 28
    assert summary["sport_breakdown"][0]["sport"] == "Run"
    assert summary["milestones"]["longest_session_min"] == 60
    assert summary["milestones"]["longest_distance_km"] == 10.0
    assert summary["milestones"]["active_weeks_streak"] >= 1















