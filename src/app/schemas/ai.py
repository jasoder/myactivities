from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class WeeklySeriesPoint(BaseModel):
    week_start: str
    label: str
    week_number: int
    range_label: str
    hours: float
    distance_km: float
    sessions: int


class PmcSeriesPoint(BaseModel):
    date: str
    ctl: float
    atl: float
    tsb: float


class SportBreakdownItem(BaseModel):
    sport: str
    hours: float
    distance_km: float
    sessions: int


class MilestonesRead(BaseModel):
    longest_session_min: int = 0
    longest_distance_km: float = 0.0
    active_weeks_streak: int = 0


class TrainingLoadResponse(BaseModel):
    athlete_id: str
    days_analyzed: int = 28
    total_activities: int = 0
    total_duration_hours: float = 0.0
    total_distance_km: float = 0.0
    average_weekly_hours: float = 0.0
    weekly_duration_hours: Dict[str, float] = Field(default_factory=dict)
    sport_distribution: Dict[str, int] = Field(default_factory=dict)
    recent_sports: List[str] = Field(default_factory=list)
    ctl: float = 0.0
    atl: float = 0.0
    tsb: float = 0.0
    form_status: str = "Optimal"
    weekly_series: List[WeeklySeriesPoint] = Field(default_factory=list)
    pmc_series: List[PmcSeriesPoint] = Field(default_factory=list)
    sport_breakdown: List[SportBreakdownItem] = Field(default_factory=list)
    milestones: MilestonesRead = Field(default_factory=MilestonesRead)


class PlanWorkoutRead(BaseModel):
    day_offset: int
    planned_date: Optional[str] = None
    name: str
    sport_type: str
    duration_min: int
    distance_m: Optional[float] = None
    intensity: Optional[float] = None
    plan_metadata: Dict[str, Any] = Field(default_factory=dict)


class RemovedWorkoutRead(BaseModel):
    id: str
    name: Optional[str] = None
    sport_type: Optional[str] = None
    planned_date: Optional[str] = None
    duration_min: int = 0


class GeneratePlanResponse(BaseModel):
    athlete_id: str
    mode: str = "plan"
    start_date: Optional[str] = None
    week_start_date: Optional[str] = None
    duration_days: int = 7
    reasoning: str = ""
    workouts: List[PlanWorkoutRead] = Field(default_factory=list)
    remove_workout_ids: List[str] = Field(default_factory=list)
    removed_workouts: List[RemovedWorkoutRead] = Field(default_factory=list)


class ConfirmPlanResponse(BaseModel):
    plan_id: str
    week_plan_id: str
    status: str


class WeeklyRecapResponse(BaseModel):
    athlete_id: str
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    week_start: Optional[str] = None
    week_end: Optional[str] = None
    duration_days: int = 7
    planned_sessions: int = 0
    completed_sessions: int = 0
    compliance_rate: float = 100.0
    total_completed_hours: float = 0.0
    summary: str = ""
    coach_feedback: Optional[str] = None
