"""
OMEGA Coaching Conversation Models

Implements the AI-native coaching conversation system that integrates
Flow, Integral, and GRIT assessment insights into personalized coaching sessions.
"""

from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Any
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


class ConversationType(str, Enum):
    FLOW_COACHING = "flow_coaching"
    INTEGRAL_COACHING = "integral_coaching"
    GRIT_COACHING = "grit_coaching"
    INTEGRATED_COACHING = "integrated_coaching"
    CRISIS_SUPPORT = "crisis_support"
    GOAL_SETTING = "goal_setting"
    REFLECTION = "reflection"


class ConversationStatus(str, Enum):
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"
    ARCHIVED = "archived"


class MessageRole(str, Enum):
    USER = "user"
    COACH = "coach"
    SYSTEM = "system"


class CoachingStyle(str, Enum):
    SOCRATIC = "socratic"           # Question-based discovery
    DIRECTIVE = "directive"         # Clear guidance and instructions
    SUPPORTIVE = "supportive"       # Empathetic and encouraging
    CHALLENGING = "challenging"     # Pushing boundaries and growth
    INTEGRATIVE = "integrative"     # Holistic and systems-based


class CoachingFocus(str, Enum):
    PERFORMANCE = "performance"
    DEVELOPMENT = "development"
    HEALING = "healing"
    INTEGRATION = "integration"
    BREAKTHROUGH = "breakthrough"


class ConversationContext(BaseModel):
    """Context information for coaching conversations"""

    # Assessment-based context
    latest_flow_score: Optional[float] = None
    latest_integral_scores: Optional[Dict[str, float]] = None
    latest_grit_score: Optional[float] = None

    # User state context
    current_challenge: Optional[str] = None
    energy_level: Optional[int] = Field(None, ge=1, le=5)
    stress_level: Optional[int] = Field(None, ge=1, le=5)
    available_time_minutes: Optional[int] = None

    # Development context
    primary_development_focus: Optional[str] = None
    recent_insights: List[str] = Field(default_factory=list)
    active_goals: List[str] = Field(default_factory=list)

    # Session context
    preferred_coaching_style: Optional[CoachingStyle] = None
    conversation_tone: Optional[str] = None  # "casual", "formal", "therapeutic"
    language_preference: str = "english"


class Message(BaseModel):
    """Individual message in a coaching conversation"""

    id: UUID = Field(default_factory=uuid4)
    conversation_id: UUID
    role: MessageRole
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)

    # Message metadata
    message_type: Optional[str] = None  # "question", "insight", "instruction", "reflection"
    confidence_score: Optional[float] = Field(None, ge=0.0, le=1.0)

    # Coaching analysis
    coaching_intent: Optional[str] = None
    emotional_tone: Optional[str] = None
    development_themes: List[str] = Field(default_factory=list)

    # Technical metadata
    model_used: Optional[str] = None
    processing_time_ms: Optional[float] = None
    token_count: Optional[int] = None


class CoachingSession(BaseModel):
    """A complete coaching conversation session"""

    id: UUID = Field(default_factory=uuid4)
    user_id: UUID
    conversation_type: ConversationType
    status: ConversationStatus = ConversationStatus.ACTIVE

    # Session metadata
    title: Optional[str] = None
    description: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None

    # Coaching configuration
    coaching_style: CoachingStyle = CoachingStyle.INTEGRATIVE
    coaching_focus: CoachingFocus = CoachingFocus.DEVELOPMENT
    session_goals: List[str] = Field(default_factory=list)

    # Context and state
    context: ConversationContext = Field(default_factory=ConversationContext)
    messages: List[Message] = Field(default_factory=list)

    # Session analytics
    total_messages: int = 0
    user_message_count: int = 0
    coach_message_count: int = 0
    session_duration_minutes: Optional[float] = None

    # Outcomes
    key_insights: List[str] = Field(default_factory=list)
    action_items: List[str] = Field(default_factory=list)
    follow_up_recommendations: List[str] = Field(default_factory=list)
    session_rating: Optional[int] = Field(None, ge=1, le=5)


class CoachingPrompt(BaseModel):
    """Template prompts for different coaching scenarios"""

    id: UUID = Field(default_factory=uuid4)
    name: str
    conversation_type: ConversationType
    coaching_style: CoachingStyle

    # Prompt configuration
    system_prompt: str
    initial_prompt: str
    follow_up_prompts: List[str] = Field(default_factory=list)

    # Context requirements
    required_context: List[str] = Field(default_factory=list)
    assessment_integration: List[str] = Field(default_factory=list)

    # Prompt metadata
    created_by: str
    version: str = "1.0"
    effectiveness_score: Optional[float] = Field(None, ge=0.0, le=1.0)


class CoachingPersona(BaseModel):
    """AI coaching persona configuration"""

    id: UUID = Field(default_factory=uuid4)
    name: str
    description: str

    # Persona characteristics
    coaching_philosophy: str
    communication_style: str
    expertise_areas: List[str] = Field(default_factory=list)

    # Personality traits
    warmth_level: int = Field(ge=1, le=5)
    directness_level: int = Field(ge=1, le=5)
    empathy_level: int = Field(ge=1, le=5)
    challenge_level: int = Field(ge=1, le=5)

    # Coaching approach
    preferred_frameworks: List[str] = Field(default_factory=list)
    question_styles: List[str] = Field(default_factory=list)
    intervention_techniques: List[str] = Field(default_factory=list)

    # Usage settings
    is_active: bool = True
    user_ratings: List[float] = Field(default_factory=list)
    usage_count: int = 0


class ConversationAnalytics(BaseModel):
    """Analytics and insights from coaching conversations"""

    id: UUID = Field(default_factory=uuid4)
    conversation_id: UUID
    user_id: UUID

    # Conversation metrics
    total_duration_minutes: float
    message_count: int
    avg_response_time_seconds: float

    # Content analysis
    dominant_themes: List[str] = Field(default_factory=list)
    emotional_journey: List[str] = Field(default_factory=list)
    coaching_effectiveness_score: float = Field(ge=0.0, le=1.0)

    # Development tracking
    insights_generated: List[str] = Field(default_factory=list)
    growth_indicators: List[str] = Field(default_factory=list)
    breakthrough_moments: List[str] = Field(default_factory=list)

    # Assessment integration
    pre_conversation_scores: Optional[Dict[str, float]] = None
    post_conversation_scores: Optional[Dict[str, float]] = None
    score_improvements: Optional[Dict[str, float]] = None

    # Quality metrics
    user_satisfaction: Optional[int] = Field(None, ge=1, le=5)
    perceived_value: Optional[int] = Field(None, ge=1, le=5)
    likelihood_to_recommend: Optional[int] = Field(None, ge=1, le=10)

    # Generated insights
    created_at: datetime = Field(default_factory=datetime.utcnow)


class CoachingGoal(BaseModel):
    """Structured coaching goals with tracking"""

    id: UUID = Field(default_factory=uuid4)
    user_id: UUID
    conversation_id: Optional[UUID] = None

    # Goal definition
    title: str
    description: str
    category: str  # "flow", "integral", "grit", "general"

    # Goal structure
    objective: str
    success_criteria: List[str] = Field(default_factory=list)
    target_date: Optional[datetime] = None

    # Progress tracking
    current_progress: float = Field(default=0.0, ge=0.0, le=1.0)
    milestones: List[str] = Field(default_factory=list)
    completed_milestones: List[str] = Field(default_factory=list)

    # Context
    related_assessments: List[UUID] = Field(default_factory=list)
    supporting_conversations: List[UUID] = Field(default_factory=list)

    # Status
    status: str = "active"  # "active", "completed", "paused", "archived"
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None


class ConversationSummary(BaseModel):
    """Summary of coaching conversation for quick reference"""

    id: UUID = Field(default_factory=uuid4)
    conversation_id: UUID
    user_id: UUID

    # Summary content
    executive_summary: str
    key_topics_discussed: List[str] = Field(default_factory=list)
    main_insights: List[str] = Field(default_factory=list)
    recommended_actions: List[str] = Field(default_factory=list)

    # Progress indicators
    growth_areas_identified: List[str] = Field(default_factory=list)
    strengths_leveraged: List[str] = Field(default_factory=list)
    challenges_addressed: List[str] = Field(default_factory=list)

    # Follow-up planning
    next_session_focus: Optional[str] = None
    homework_assignments: List[str] = Field(default_factory=list)
    check_in_schedule: Optional[str] = None

    # Quality metrics
    session_effectiveness: float = Field(ge=0.0, le=1.0)
    user_engagement_level: float = Field(ge=0.0, le=1.0)
    coaching_quality_score: float = Field(ge=0.0, le=1.0)

    # Metadata
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    auto_generated: bool = True
    reviewed_by_user: bool = False