"""
OMEGA Assessment Data Models

Implements the three core assessment frameworks:
1. Flow State Assessment (4-dimension daily check-in)
2. Integral Theory Assessment (5-dimension radar)
3. GRIT Methodology Assessment (resilience and persistence)
"""

from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


class AssessmentType(str, Enum):
    FLOW_DAILY = "flow_daily"
    INTEGRAL_RADAR = "integral_radar"
    GRIT_ASSESSMENT = "grit_assessment"


class FlowDimension(str, Enum):
    STRUGGLE = "struggle"
    RELEASE = "release"
    FLOW = "flow"
    RECOVERY = "recovery"


class IntegralDimension(str, Enum):
    WAKE_UP = "wake_up"      # Consciousness states
    GROW_UP = "grow_up"      # Developmental stages
    CLEAN_UP = "clean_up"    # Shadow work/integration
    OPEN_UP = "open_up"      # Heart/emotional intelligence
    SHOW_UP = "show_up"      # Service/contribution


class GRITDimension(str, Enum):
    CONSISTENCY = "consistency"           # Consistency of interests
    PERSEVERANCE = "perseverance"        # Perseverance of effort
    PASSION = "passion"                  # Passion for long-term goals
    RESILIENCE = "resilience"            # Resilience in face of failure


class FlowTrigger(str, Enum):
    CLEAR_GOALS = "clear_goals"
    IMMEDIATE_FEEDBACK = "immediate_feedback"
    CHALLENGE_SKILLS_BALANCE = "challenge_skills_balance"
    DEEP_CONCENTRATION = "deep_concentration"
    PRESENT_MOMENT = "present_moment"
    INTRINSIC_MOTIVATION = "intrinsic_motivation"
    SENSE_OF_CONTROL = "sense_of_control"
    ALTERED_TIME = "altered_time"
    RICH_ENVIRONMENT = "rich_environment"
    UNPREDICTABILITY = "unpredictability"
    COMPLEXITY = "complexity"
    NOVELTY = "novelty"
    HIGH_CONSEQUENCES = "high_consequences"
    CREATIVITY = "creativity"
    PATTERN_RECOGNITION = "pattern_recognition"
    LATERAL_THINKING = "lateral_thinking"
    ACTION_AWARENESS = "action_awareness"
    SELF_CONSCIOUSNESS = "self_consciousness"
    TRANSFORMATION = "transformation"
    PEAK_PERFORMANCE = "peak_performance"
    SHARED_GOALS = "shared_goals"
    EQUAL_PARTICIPATION = "equal_participation"


class FlowBlocker(str, Enum):
    MULTITASKING = "multitasking"
    INTERRUPTIONS = "interruptions"
    UNCLEAR_GOALS = "unclear_goals"
    LACK_FEEDBACK = "lack_feedback"
    SKILL_CHALLENGE_MISMATCH = "skill_challenge_mismatch"
    EXTERNAL_DISTRACTIONS = "external_distractions"
    NEGATIVE_SELF_TALK = "negative_self_talk"
    FEAR_FAILURE = "fear_failure"
    PERFECTIONISM = "perfectionism"
    PHYSICAL_DISCOMFORT = "physical_discomfort"


class BaseAssessment(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    user_id: UUID
    assessment_type: AssessmentType
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    notes: Optional[str] = None
    context: Optional[Dict] = Field(default_factory=dict)


class FlowDailyAssessment(BaseAssessment):
    assessment_type: AssessmentType = Field(default=AssessmentType.FLOW_DAILY)

    # Core 4-dimension scores (1-5 scale)
    struggle_score: int = Field(ge=1, le=5, description="Level of optimal challenge/struggle")
    release_score: int = Field(ge=1, le=5, description="Ability to let go and trust the process")
    flow_score: int = Field(ge=1, le=5, description="Experience of effortless focus")
    recovery_score: int = Field(ge=1, le=5, description="Quality of rest and integration")

    # Optional trigger/blocker audit
    triggers_present: List[FlowTrigger] = Field(default_factory=list)
    blockers_present: List[FlowBlocker] = Field(default_factory=list)

    # Context metadata
    activity_category: Optional[str] = None
    duration_minutes: Optional[int] = None
    energy_level: Optional[int] = Field(None, ge=1, le=5)
    stress_level: Optional[int] = Field(None, ge=1, le=5)


class IntegralRadarAssessment(BaseAssessment):
    assessment_type: AssessmentType = Field(default=AssessmentType.INTEGRAL_RADAR)

    # 5-dimension scores (1-10 scale for more granularity)
    wake_up_score: int = Field(ge=1, le=10, description="Consciousness states and awareness")
    grow_up_score: int = Field(ge=1, le=10, description="Developmental complexity and perspective")
    clean_up_score: int = Field(ge=1, le=10, description="Shadow integration and psychological health")
    open_up_score: int = Field(ge=1, le=10, description="Heart opening and emotional intelligence")
    show_up_score: int = Field(ge=1, le=10, description="Service and authentic contribution")

    # Development focus areas
    primary_focus: Optional[IntegralDimension] = None
    secondary_focus: Optional[IntegralDimension] = None
    growth_edges: List[str] = Field(default_factory=list)

    # Reflection questions responses
    reflection_responses: Dict[str, str] = Field(default_factory=dict)


class GRITAssessment(BaseAssessment):
    assessment_type: AssessmentType = Field(default=AssessmentType.GRIT_ASSESSMENT)

    # 4-dimension GRIT scores (1-7 scale, following Angela Duckworth's scale)
    consistency_score: int = Field(ge=1, le=7, description="Consistency of interests over time")
    perseverance_score: int = Field(ge=1, le=7, description="Perseverance of effort despite obstacles")
    passion_score: int = Field(ge=1, le=7, description="Passion for long-term goals")
    resilience_score: int = Field(ge=1, le=7, description="Resilience in face of failure and setbacks")

    # Current challenge context
    current_challenge: Optional[str] = None
    challenge_duration_days: Optional[int] = None
    previous_similar_challenges: List[str] = Field(default_factory=list)

    # Strategy tracking
    coping_strategies: List[str] = Field(default_factory=list)
    support_systems: List[str] = Field(default_factory=list)


class AssessmentInsight(BaseModel):
    """Generated insights from assessment analysis"""
    id: UUID = Field(default_factory=uuid4)
    assessment_id: UUID
    insight_type: str
    title: str
    description: str
    confidence_score: float = Field(ge=0.0, le=1.0)
    actionable_recommendations: List[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class DevelopmentPattern(BaseModel):
    """Identified patterns across multiple assessments"""
    id: UUID = Field(default_factory=uuid4)
    user_id: UUID
    pattern_type: str
    description: str
    supporting_assessments: List[UUID] = Field(default_factory=list)
    trend_direction: str  # "improving", "declining", "stable", "cyclical"
    confidence_score: float = Field(ge=0.0, le=1.0)
    recommendations: List[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    last_updated: datetime = Field(default_factory=datetime.utcnow)