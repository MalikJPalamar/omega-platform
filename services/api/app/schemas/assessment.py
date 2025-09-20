"""
OMEGA Assessment API Schemas

Request/Response schemas for assessment endpoints.
"""

from datetime import datetime
from typing import Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, Field

from app.models.assessment import (
    AssessmentType,
    FlowDimension,
    IntegralDimension,
    GRITDimension,
    FlowTrigger,
    FlowBlocker,
)


# Request Schemas
class FlowDailyAssessmentRequest(BaseModel):
    struggle_score: int = Field(ge=1, le=5)
    release_score: int = Field(ge=1, le=5)
    flow_score: int = Field(ge=1, le=5)
    recovery_score: int = Field(ge=1, le=5)

    triggers_present: List[FlowTrigger] = Field(default_factory=list)
    blockers_present: List[FlowBlocker] = Field(default_factory=list)

    activity_category: Optional[str] = None
    duration_minutes: Optional[int] = None
    energy_level: Optional[int] = Field(None, ge=1, le=5)
    stress_level: Optional[int] = Field(None, ge=1, le=5)
    notes: Optional[str] = None


class IntegralRadarAssessmentRequest(BaseModel):
    wake_up_score: int = Field(ge=1, le=10)
    grow_up_score: int = Field(ge=1, le=10)
    clean_up_score: int = Field(ge=1, le=10)
    open_up_score: int = Field(ge=1, le=10)
    show_up_score: int = Field(ge=1, le=10)

    primary_focus: Optional[IntegralDimension] = None
    secondary_focus: Optional[IntegralDimension] = None
    growth_edges: List[str] = Field(default_factory=list)
    reflection_responses: Dict[str, str] = Field(default_factory=dict)
    notes: Optional[str] = None


class GRITAssessmentRequest(BaseModel):
    consistency_score: int = Field(ge=1, le=7)
    perseverance_score: int = Field(ge=1, le=7)
    passion_score: int = Field(ge=1, le=7)
    resilience_score: int = Field(ge=1, le=7)

    current_challenge: Optional[str] = None
    challenge_duration_days: Optional[int] = None
    previous_similar_challenges: List[str] = Field(default_factory=list)
    coping_strategies: List[str] = Field(default_factory=list)
    support_systems: List[str] = Field(default_factory=list)
    notes: Optional[str] = None


# Response Schemas
class AssessmentResponse(BaseModel):
    id: UUID
    user_id: UUID
    assessment_type: AssessmentType
    created_at: datetime
    updated_at: datetime
    notes: Optional[str]


class FlowDailyAssessmentResponse(AssessmentResponse):
    struggle_score: int
    release_score: int
    flow_score: int
    recovery_score: int

    triggers_present: List[FlowTrigger]
    blockers_present: List[FlowBlocker]

    activity_category: Optional[str]
    duration_minutes: Optional[int]
    energy_level: Optional[int]
    stress_level: Optional[int]

    # Computed fields
    overall_flow_score: Optional[float] = None
    flow_state_achieved: Optional[bool] = None


class IntegralRadarAssessmentResponse(AssessmentResponse):
    wake_up_score: int
    grow_up_score: int
    clean_up_score: int
    open_up_score: int
    show_up_score: int

    primary_focus: Optional[IntegralDimension]
    secondary_focus: Optional[IntegralDimension]
    growth_edges: List[str]
    reflection_responses: Dict[str, str]

    # Computed fields
    overall_development_score: Optional[float] = None
    most_developed_dimension: Optional[IntegralDimension] = None
    least_developed_dimension: Optional[IntegralDimension] = None


class GRITAssessmentResponse(AssessmentResponse):
    consistency_score: int
    perseverance_score: int
    passion_score: int
    resilience_score: int

    current_challenge: Optional[str]
    challenge_duration_days: Optional[int]
    previous_similar_challenges: List[str]
    coping_strategies: List[str]
    support_systems: List[str]

    # Computed fields
    overall_grit_score: Optional[float] = None
    grit_level: Optional[str] = None  # "low", "moderate", "high", "exceptional"


class AssessmentInsightResponse(BaseModel):
    id: UUID
    assessment_id: UUID
    insight_type: str
    title: str
    description: str
    confidence_score: float
    actionable_recommendations: List[str]
    created_at: datetime


class DevelopmentPatternResponse(BaseModel):
    id: UUID
    user_id: UUID
    pattern_type: str
    description: str
    supporting_assessments: List[UUID]
    trend_direction: str
    confidence_score: float
    recommendations: List[str]
    created_at: datetime
    last_updated: datetime


class AssessmentHistoryResponse(BaseModel):
    """Aggregated assessment history for analytics"""
    user_id: UUID
    assessment_type: AssessmentType
    total_assessments: int
    date_range: Dict[str, datetime]

    # Summary statistics
    average_scores: Dict[str, float]
    trend_analysis: Dict[str, str]
    key_insights: List[str]

    # Recent assessments
    recent_assessments: List[AssessmentResponse]


class DashboardSummaryResponse(BaseModel):
    """Integrated dashboard showing all assessment types"""
    user_id: UUID
    generated_at: datetime

    # Current state
    latest_flow_assessment: Optional[FlowDailyAssessmentResponse]
    latest_integral_assessment: Optional[IntegralRadarAssessmentResponse]
    latest_grit_assessment: Optional[GRITAssessmentResponse]

    # Trends (7-day, 30-day)
    flow_trends: Dict[str, float]
    integral_trends: Dict[str, float]
    grit_trends: Dict[str, float]

    # Insights and recommendations
    priority_insights: List[AssessmentInsightResponse]
    development_patterns: List[DevelopmentPatternResponse]
    recommended_actions: List[str]

    # Engagement metrics
    assessment_frequency: Dict[str, int]
    consistency_score: float
    growth_momentum: float


# Query Parameters
class AssessmentQueryParams(BaseModel):
    assessment_type: Optional[AssessmentType] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    limit: int = Field(default=50, ge=1, le=500)
    offset: int = Field(default=0, ge=0)
    include_insights: bool = Field(default=False)