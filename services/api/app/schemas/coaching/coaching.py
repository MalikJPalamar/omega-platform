"""
OMEGA Coaching API Schemas

Request/Response schemas for coaching conversation endpoints.
"""

from datetime import datetime
from typing import Dict, List, Optional, Any
from uuid import UUID

from pydantic import BaseModel, Field

from app.models.coaching import (
    ConversationType,
    CoachingStyle,
    CoachingFocus,
    MessageRole,
    ConversationStatus,
)


# Request Schemas
class StartConversationRequest(BaseModel):
    conversation_type: ConversationType
    coaching_style: CoachingStyle = CoachingStyle.INTEGRATIVE
    coaching_focus: Optional[CoachingFocus] = None

    # Optional context
    current_challenge: Optional[str] = None
    energy_level: Optional[int] = Field(None, ge=1, le=5)
    stress_level: Optional[int] = Field(None, ge=1, le=5)
    available_time_minutes: Optional[int] = None
    preferred_coaching_style: Optional[CoachingStyle] = None
    conversation_tone: Optional[str] = None

    # Session goals
    session_goals: List[str] = Field(default_factory=list)


class ContinueConversationRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    message_type: Optional[str] = None


class EndConversationRequest(BaseModel):
    session_rating: Optional[int] = Field(None, ge=1, le=5)
    feedback: Optional[str] = None


# Response Schemas
class MessageResponse(BaseModel):
    id: UUID
    role: MessageRole
    content: str
    timestamp: datetime
    message_type: Optional[str]
    coaching_intent: Optional[str]
    emotional_tone: Optional[str]
    confidence_score: Optional[float]


class ConversationContextResponse(BaseModel):
    latest_flow_score: Optional[float]
    latest_integral_scores: Optional[Dict[str, float]]
    latest_grit_score: Optional[float]
    current_challenge: Optional[str]
    energy_level: Optional[int]
    stress_level: Optional[int]
    available_time_minutes: Optional[int]
    primary_development_focus: Optional[str]
    recent_insights: List[str]
    active_goals: List[str]


class CoachingSessionResponse(BaseModel):
    id: UUID
    user_id: UUID
    conversation_type: ConversationType
    status: ConversationStatus

    title: Optional[str]
    description: Optional[str]
    created_at: datetime
    updated_at: datetime
    completed_at: Optional[datetime]

    coaching_style: CoachingStyle
    coaching_focus: Optional[CoachingFocus]
    session_goals: List[str]

    context: ConversationContextResponse
    messages: List[MessageResponse]

    total_messages: int
    user_message_count: int
    coach_message_count: int
    session_duration_minutes: Optional[float]

    key_insights: List[str]
    action_items: List[str]
    follow_up_recommendations: List[str]
    session_rating: Optional[int]


class StartConversationResponse(BaseModel):
    session: CoachingSessionResponse
    opening_message: MessageResponse


class ContinueConversationResponse(BaseModel):
    session: CoachingSessionResponse
    coach_response: MessageResponse


class ConversationSummaryResponse(BaseModel):
    id: UUID
    conversation_id: UUID
    user_id: UUID

    executive_summary: str
    key_topics_discussed: List[str]
    main_insights: List[str]
    recommended_actions: List[str]

    growth_areas_identified: List[str]
    strengths_leveraged: List[str]
    challenges_addressed: List[str]

    next_session_focus: Optional[str]
    homework_assignments: List[str]
    check_in_schedule: Optional[str]

    session_effectiveness: float
    user_engagement_level: float
    coaching_quality_score: float

    generated_at: datetime
    auto_generated: bool
    reviewed_by_user: bool


class ConversationAnalyticsResponse(BaseModel):
    id: UUID
    conversation_id: UUID
    user_id: UUID

    total_duration_minutes: float
    message_count: int
    avg_response_time_seconds: float

    dominant_themes: List[str]
    emotional_journey: List[str]
    coaching_effectiveness_score: float

    insights_generated: List[str]
    growth_indicators: List[str]
    breakthrough_moments: List[str]

    pre_conversation_scores: Optional[Dict[str, float]]
    post_conversation_scores: Optional[Dict[str, float]]
    score_improvements: Optional[Dict[str, float]]

    user_satisfaction: Optional[int]
    perceived_value: Optional[int]
    likelihood_to_recommend: Optional[int]

    created_at: datetime


class CoachingHistoryResponse(BaseModel):
    user_id: UUID
    total_sessions: int
    total_duration_minutes: float

    conversation_types: Dict[str, int]
    coaching_styles: Dict[str, int]

    avg_session_rating: Optional[float]
    avg_session_duration: float

    recent_sessions: List[CoachingSessionResponse]

    # Trends and patterns
    engagement_trend: str  # "improving", "declining", "stable"
    preferred_conversation_type: Optional[ConversationType]
    preferred_coaching_style: Optional[CoachingStyle]

    # Development insights
    key_growth_areas: List[str]
    recurring_themes: List[str]
    progress_indicators: List[str]


class CoachingDashboardResponse(BaseModel):
    user_id: UUID
    generated_at: datetime

    # Current state
    active_session: Optional[CoachingSessionResponse]
    recent_sessions: List[CoachingSessionResponse]

    # Statistics
    total_coaching_hours: float
    sessions_this_month: int
    avg_session_effectiveness: float

    # Insights and recommendations
    priority_insights: List[str]
    recommended_session_types: List[ConversationType]
    suggested_coaching_focus: List[str]

    # Progress tracking
    development_momentum: float
    consistency_score: float
    engagement_level: float

    # Goal tracking
    active_goals: List[str]
    completed_goals: int
    goal_completion_rate: float


class CoachingPersonaResponse(BaseModel):
    id: UUID
    name: str
    description: str

    coaching_philosophy: str
    communication_style: str
    expertise_areas: List[str]

    warmth_level: int
    directness_level: int
    empathy_level: int
    challenge_level: int

    preferred_frameworks: List[str]
    question_styles: List[str]
    intervention_techniques: List[str]

    is_active: bool
    avg_user_rating: Optional[float]
    usage_count: int


# Query Parameters
class ConversationQueryParams(BaseModel):
    conversation_type: Optional[ConversationType] = None
    status: Optional[ConversationStatus] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    limit: int = Field(default=20, ge=1, le=100)
    offset: int = Field(default=0, ge=0)
    include_messages: bool = Field(default=True)


class CoachingAnalyticsParams(BaseModel):
    period_days: int = Field(default=30, ge=1, le=365)
    conversation_type: Optional[ConversationType] = None
    include_detailed_metrics: bool = Field(default=False)


# Integration Schemas
class AssessmentIntegrationRequest(BaseModel):
    """Request to integrate recent assessment data into coaching context"""
    include_flow_data: bool = True
    include_integral_data: bool = True
    include_grit_data: bool = True
    days_back: int = Field(default=7, ge=1, le=30)


class CoachingGoalRequest(BaseModel):
    title: str = Field(..., min_length=3, max_length=200)
    description: str = Field(..., min_length=10, max_length=1000)
    category: str  # "flow", "integral", "grit", "general"

    objective: str = Field(..., min_length=10, max_length=500)
    success_criteria: List[str] = Field(..., min_items=1, max_items=10)
    target_date: Optional[datetime] = None

    related_assessment_ids: List[UUID] = Field(default_factory=list)


class CoachingGoalResponse(BaseModel):
    id: UUID
    user_id: UUID
    conversation_id: Optional[UUID]

    title: str
    description: str
    category: str

    objective: str
    success_criteria: List[str]
    target_date: Optional[datetime]

    current_progress: float
    milestones: List[str]
    completed_milestones: List[str]

    related_assessments: List[UUID]
    supporting_conversations: List[UUID]

    status: str
    created_at: datetime
    updated_at: datetime
    completed_at: Optional[datetime]


class UpdateGoalProgressRequest(BaseModel):
    progress: float = Field(..., ge=0.0, le=1.0)
    completed_milestone: Optional[str] = None
    notes: Optional[str] = None
    supporting_conversation_id: Optional[UUID] = None