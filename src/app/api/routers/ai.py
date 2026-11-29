import logging
from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Body, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.athlete import Athlete
from app.services.auth_service import get_current_athlete
from app.core.security_middleware import rate_limit
from app.db.session import get_db
from app.ai.planner_service import (
    generate_adaptive_plan,
    confirm_adaptive_plan,
    generate_weekly_recap,
)
from app.ai.load_analysis_service import calculate_athlete_training_load
from app.schemas.activities import ConfirmPlanRequest, GeneratePlanRequest
from app.schemas.ai import (
    ConfirmPlanResponse,
    GeneratePlanResponse,
    TrainingLoadResponse,
    WeeklyRecapResponse,
)

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/training-load", response_model=TrainingLoadResponse)
async def get_training_load(
    days_back: int = Query(28, ge=1, le=365, description="Number of days to analyze"),
    current_athlete: Athlete = Depends(get_current_athlete),
    db: AsyncSession = Depends(get_db),
):
    """Calculate historical training load for the authenticated athlete."""
    return await calculate_athlete_training_load(db, current_athlete.id, days_back=days_back)


@router.post(
    "/generate-plan",
    response_model=GeneratePlanResponse,
    dependencies=[Depends(rate_limit(20, 60, "ai_generate"))],
)
async def generate_plan_preview(
    start_date: datetime = Query(..., description="Start date of the training plan"),
    duration_days: int = Query(7, ge=1, le=60, description="Plan duration in days (1 to 60)"),
    user_prompt: Optional[str] = Query(None, max_length=1000, description="Custom coaching request"),
    body: Optional[GeneratePlanRequest] = Body(default=None),
    current_athlete: Athlete = Depends(get_current_athlete),
    db: AsyncSession = Depends(get_db),
):
    """Generate an AI adaptive training plan preview (1 to 60 days) or answer a coaching question."""
    try:
        kwargs: dict = {
            "start_date": start_date,
            "duration_days": duration_days,
            "user_prompt": user_prompt,
        }
        if body and body.chat_history:
            kwargs["chat_history"] = [t.model_dump() for t in body.chat_history]
        if body and body.draft_plan is not None:
            kwargs["draft_plan"] = body.draft_plan
        return await generate_adaptive_plan(db, current_athlete.id, **kwargs)
    except ValueError:
        raise HTTPException(status_code=404, detail="Athlete profile not found.")
    except Exception:
        logger.exception("Planning generation failed for athlete_id=%s", current_athlete.id)
        raise HTTPException(status_code=500, detail="Planning generation failed.")


@router.post("/confirm-plan", response_model=ConfirmPlanResponse, status_code=status.HTTP_201_CREATED)
async def confirm_plan_endpoint(
    plan_payload: ConfirmPlanRequest,
    current_athlete: Athlete = Depends(get_current_athlete),
    db: AsyncSession = Depends(get_db),
):
    """Confirm and write the AI generated plan and removals to DB for the authenticated athlete."""
    try:
        payload_dict = plan_payload.model_dump(mode="json")
        payload_dict["athlete_id"] = str(current_athlete.id)
        plan = await confirm_adaptive_plan(db, current_athlete.id, payload_dict)
        return {"plan_id": str(plan.id), "week_plan_id": str(plan.id), "status": plan.status}
    except Exception:
        logger.exception("Failed to confirm plan for athlete_id=%s", current_athlete.id)
        raise HTTPException(status_code=400, detail="Failed to confirm training plan.")


@router.get("/weekly-recap", response_model=WeeklyRecapResponse)
async def get_weekly_recap_endpoint(
    week_start: datetime = Query(..., description="Start date of the week to recap"),
    duration_days: int = Query(7, ge=1, le=60, description="Duration in days to recap"),
    current_athlete: Athlete = Depends(get_current_athlete),
    db: AsyncSession = Depends(get_db),
):
    """Generate recap comparing planned vs completed activities."""
    return await generate_weekly_recap(db, current_athlete.id, week_start, duration_days=duration_days)
