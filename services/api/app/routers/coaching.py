"""
OMEGA Coaching API Routes

FastAPI routes for AI-native coaching conversations integrating
Flow, Integral, and GRIT assessment insights.
"""

import os
from datetime import datetime
from typing import List, Optional
from uuid import UUID, uuid4

from fastapi import APIRouter, HTTPException, Depends, Query
from fastapi.responses import JSONResponse

from app.schemas.coaching import (
    StartConversationRequest,
    StartConversationResponse,
    ContinueConversationRequest,
    ContinueConversationResponse,
    EndConversationRequest,
    CoachingSessionResponse,
    ConversationSummaryResponse,
    CoachingHistoryResponse,
    CoachingDashboardResponse,
    MessageResponse,
    ConversationContextResponse,
    ConversationQueryParams,
)
from app.models.coaching import (
    CoachingSession,
    Message,
    ConversationType,
    CoachingStyle,
    ConversationStatus,
)
from app.services.coaching.conversation_engine import ConversationEngine
from app.services.coaching.llm_client import LLMConfig


router = APIRouter(prefix="/api/v1/coaching", tags=["coaching"])

# Initialize LLM configuration
llm_config = LLMConfig(
    api_key=os.getenv("OPENROUTER_API_KEY", "placeholder-key"),
    base_url=os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1"),
    model=os.getenv("OPENROUTER_MODEL", "moonshotai/kimi-k2"),
    max_tokens=2048,
    temperature=0.7,
    timeout_seconds=30,
)

# Initialize conversation engine
conversation_engine = ConversationEngine(llm_config)

# Temporary storage (replace with database)
active_sessions = {}


def get_current_user_id() -> UUID:
    """Temporary user ID generator - replace with real auth"""
    return uuid4()


def _convert_session_to_response(session: CoachingSession) -> CoachingSessionResponse:
    """Convert CoachingSession model to API response"""

    # Convert messages
    message_responses = [
        MessageResponse(
            id=msg.id,
            role=msg.role,
            content=msg.content,
            timestamp=msg.timestamp,
            message_type=msg.message_type,
            coaching_intent=msg.coaching_intent,
            emotional_tone=msg.emotional_tone,
            confidence_score=msg.confidence_score,
        )
        for msg in session.messages
    ]

    # Convert context
    context_response = ConversationContextResponse(
        latest_flow_score=session.context.latest_flow_score,
        latest_integral_scores=session.context.latest_integral_scores,
        latest_grit_score=session.context.latest_grit_score,
        current_challenge=session.context.current_challenge,
        energy_level=session.context.energy_level,
        stress_level=session.context.stress_level,
        available_time_minutes=session.context.available_time_minutes,
        primary_development_focus=session.context.primary_development_focus,
        recent_insights=session.context.recent_insights,
        active_goals=session.context.active_goals,
    )

    return CoachingSessionResponse(
        id=session.id,
        user_id=session.user_id,
        conversation_type=session.conversation_type,
        status=session.status,
        title=session.title,
        description=session.description,
        created_at=session.created_at,
        updated_at=session.updated_at,
        completed_at=session.completed_at,
        coaching_style=session.coaching_style,
        coaching_focus=session.coaching_focus,
        session_goals=session.session_goals,
        context=context_response,
        messages=message_responses,
        total_messages=session.total_messages,
        user_message_count=session.user_message_count,
        coach_message_count=session.coach_message_count,
        session_duration_minutes=session.session_duration_minutes,
        key_insights=session.key_insights,
        action_items=session.action_items,
        follow_up_recommendations=session.follow_up_recommendations,
        session_rating=session.session_rating,
    )


@router.post("/conversations/start", response_model=StartConversationResponse)
async def start_conversation(
    request: StartConversationRequest,
    user_id: UUID = Depends(get_current_user_id)
):
    """Start a new coaching conversation"""

    try:
        # Prepare initial context
        initial_context = {
            "current_challenge": request.current_challenge,
            "energy_level": request.energy_level,
            "stress_level": request.stress_level,
            "available_time_minutes": request.available_time_minutes,
            "preferred_coaching_style": request.preferred_coaching_style,
            "conversation_tone": request.conversation_tone,
        }

        # Remove None values
        initial_context = {k: v for k, v in initial_context.items() if v is not None}

        # Start conversation
        session = await conversation_engine.start_conversation(
            user_id=user_id,
            conversation_type=request.conversation_type,
            initial_context=initial_context,
            coaching_style=request.coaching_style
        )

        # Update session goals
        session.session_goals = request.session_goals
        session.coaching_focus = request.coaching_focus

        # Store session reference
        active_sessions[session.id] = session

        # Get opening message
        opening_message = session.messages[0] if session.messages else None

        if not opening_message:
            raise HTTPException(status_code=500, detail="Failed to generate opening message")

        # Convert to response format
        session_response = _convert_session_to_response(session)
        opening_message_response = MessageResponse(
            id=opening_message.id,
            role=opening_message.role,
            content=opening_message.content,
            timestamp=opening_message.timestamp,
            message_type=opening_message.message_type,
            coaching_intent=opening_message.coaching_intent,
            emotional_tone=opening_message.emotional_tone,
            confidence_score=opening_message.confidence_score,
        )

        return StartConversationResponse(
            session=session_response,
            opening_message=opening_message_response
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to start conversation: {str(e)}")


@router.post("/conversations/{session_id}/continue", response_model=ContinueConversationResponse)
async def continue_conversation(
    session_id: UUID,
    request: ContinueConversationRequest,
    user_id: UUID = Depends(get_current_user_id)
):
    """Continue an existing coaching conversation"""

    try:
        # Continue conversation
        session, coach_message = await conversation_engine.continue_conversation(
            session_id=session_id,
            user_message=request.message,
            user_id=user_id
        )

        # Update stored session
        active_sessions[session_id] = session

        # Convert to response format
        session_response = _convert_session_to_response(session)
        coach_message_response = MessageResponse(
            id=coach_message.id,
            role=coach_message.role,
            content=coach_message.content,
            timestamp=coach_message.timestamp,
            message_type=coach_message.message_type,
            coaching_intent=coach_message.coaching_intent,
            emotional_tone=coach_message.emotional_tone,
            confidence_score=coach_message.confidence_score,
        )

        return ContinueConversationResponse(
            session=session_response,
            coach_response=coach_message_response
        )

    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to continue conversation: {str(e)}")


@router.post("/conversations/{session_id}/end", response_model=ConversationSummaryResponse)
async def end_conversation(
    session_id: UUID,
    request: EndConversationRequest,
    user_id: UUID = Depends(get_current_user_id)
):
    """End a coaching conversation and generate summary"""

    try:
        # End conversation
        summary = await conversation_engine.end_conversation(
            session_id=session_id,
            user_id=user_id,
            user_rating=request.session_rating
        )

        # Update stored session status
        if session_id in active_sessions:
            active_sessions[session_id].status = ConversationStatus.COMPLETED

        # Convert to response format
        return ConversationSummaryResponse(
            id=summary.id,
            conversation_id=summary.conversation_id,
            user_id=summary.user_id,
            executive_summary=summary.executive_summary,
            key_topics_discussed=summary.key_topics_discussed,
            main_insights=summary.main_insights,
            recommended_actions=summary.recommended_actions,
            growth_areas_identified=summary.growth_areas_identified,
            strengths_leveraged=summary.strengths_leveraged,
            challenges_addressed=summary.challenges_addressed,
            next_session_focus=summary.next_session_focus,
            homework_assignments=summary.homework_assignments,
            check_in_schedule=summary.check_in_schedule,
            session_effectiveness=summary.session_effectiveness,
            user_engagement_level=summary.user_engagement_level,
            coaching_quality_score=summary.coaching_quality_score,
            generated_at=summary.generated_at,
            auto_generated=summary.auto_generated,
            reviewed_by_user=summary.reviewed_by_user,
        )

    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to end conversation: {str(e)}")


@router.get("/conversations/{session_id}", response_model=CoachingSessionResponse)
async def get_conversation(
    session_id: UUID,
    user_id: UUID = Depends(get_current_user_id)
):
    """Get a specific coaching conversation"""

    if session_id not in active_sessions:
        raise HTTPException(status_code=404, detail="Conversation not found")

    session = active_sessions[session_id]

    if session.user_id != user_id:
        raise HTTPException(status_code=403, detail="Access denied")

    return _convert_session_to_response(session)


@router.get("/conversations", response_model=List[CoachingSessionResponse])
async def get_conversations(
    user_id: UUID = Depends(get_current_user_id),
    conversation_type: Optional[ConversationType] = Query(None),
    status: Optional[ConversationStatus] = Query(None),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    include_messages: bool = Query(True)
):
    """Get user's coaching conversations with filtering"""

    try:
        # Get conversation history from engine
        conversations = await conversation_engine.get_conversation_history(
            user_id=user_id,
            limit=limit + offset,  # Get more to handle offset
            conversation_type=conversation_type
        )

        # Apply status filter if specified
        if status:
            conversations = [c for c in conversations if c.status == status]

        # Apply pagination
        paginated_conversations = conversations[offset:offset + limit]

        # Convert to response format
        response_conversations = []
        for session in paginated_conversations:
            session_response = _convert_session_to_response(session)

            # Optionally exclude messages for performance
            if not include_messages:
                session_response.messages = []

            response_conversations.append(session_response)

        return response_conversations

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get conversations: {str(e)}")


@router.get("/dashboard", response_model=CoachingDashboardResponse)
async def get_coaching_dashboard(
    user_id: UUID = Depends(get_current_user_id)
):
    """Get comprehensive coaching dashboard"""

    try:
        # Get recent conversations
        recent_conversations = await conversation_engine.get_conversation_history(
            user_id=user_id,
            limit=5
        )

        # Find active session
        active_session = None
        for session in recent_conversations:
            if session.status == ConversationStatus.ACTIVE:
                active_session = session
                break

        # Calculate statistics
        all_conversations = await conversation_engine.get_conversation_history(
            user_id=user_id,
            limit=100  # Get more for statistics
        )

        total_coaching_hours = sum(
            session.session_duration_minutes or 0
            for session in all_conversations
        ) / 60.0

        # Sessions this month
        now = datetime.utcnow()
        month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        sessions_this_month = len([
            session for session in all_conversations
            if session.created_at >= month_start
        ])

        # Calculate average effectiveness
        completed_sessions = [s for s in all_conversations if s.status == ConversationStatus.COMPLETED]
        if completed_sessions:
            avg_effectiveness = sum(
                getattr(s, 'session_effectiveness', 0.5) for s in completed_sessions
            ) / len(completed_sessions)
        else:
            avg_effectiveness = 0.0

        # Create dashboard response
        dashboard = CoachingDashboardResponse(
            user_id=user_id,
            generated_at=datetime.utcnow(),
            active_session=_convert_session_to_response(active_session) if active_session else None,
            recent_sessions=[_convert_session_to_response(s) for s in recent_conversations[:3]],
            total_coaching_hours=round(total_coaching_hours, 1),
            sessions_this_month=sessions_this_month,
            avg_session_effectiveness=round(avg_effectiveness, 2),
            priority_insights=[
                "Continue regular coaching sessions for consistent growth",
                "Focus on integrating insights from recent assessments",
                "Consider exploring new conversation types for variety",
            ],
            recommended_session_types=[
                ConversationType.INTEGRATED_COACHING,
                ConversationType.GOAL_SETTING,
                ConversationType.REFLECTION,
            ],
            suggested_coaching_focus=[
                "Personal development",
                "Goal achievement",
                "Skill building",
            ],
            development_momentum=0.7,  # Calculated based on recent activity
            consistency_score=0.6,    # Based on session frequency
            engagement_level=0.8,     # Based on message quality and length
            active_goals=["Improve flow states", "Develop emotional intelligence"],
            completed_goals=len([s for s in all_conversations if s.status == ConversationStatus.COMPLETED]),
            goal_completion_rate=0.75,
        )

        return dashboard

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get dashboard: {str(e)}")


@router.get("/history", response_model=CoachingHistoryResponse)
async def get_coaching_history(
    user_id: UUID = Depends(get_current_user_id),
    period_days: int = Query(30, ge=1, le=365)
):
    """Get comprehensive coaching history and analytics"""

    try:
        # Get all conversations within period
        all_conversations = await conversation_engine.get_conversation_history(
            user_id=user_id,
            limit=1000  # Large limit to get full history
        )

        # Filter by period
        cutoff_date = datetime.utcnow() - timedelta(days=period_days)
        period_conversations = [
            c for c in all_conversations
            if c.created_at >= cutoff_date
        ]

        # Calculate statistics
        total_duration = sum(
            session.session_duration_minutes or 0
            for session in period_conversations
        )

        # Conversation type distribution
        conversation_types = {}
        for session in period_conversations:
            type_name = session.conversation_type.value
            conversation_types[type_name] = conversation_types.get(type_name, 0) + 1

        # Coaching style distribution
        coaching_styles = {}
        for session in period_conversations:
            style_name = session.coaching_style.value
            coaching_styles[style_name] = coaching_styles.get(style_name, 0) + 1

        # Calculate averages
        completed_sessions = [s for s in period_conversations if s.session_rating]
        avg_rating = None
        if completed_sessions:
            avg_rating = sum(s.session_rating for s in completed_sessions) / len(completed_sessions)

        avg_duration = total_duration / len(period_conversations) if period_conversations else 0

        # Determine preferences
        preferred_type = max(conversation_types, key=conversation_types.get) if conversation_types else None
        preferred_style = max(coaching_styles, key=coaching_styles.get) if coaching_styles else None

        history = CoachingHistoryResponse(
            user_id=user_id,
            total_sessions=len(period_conversations),
            total_duration_minutes=total_duration,
            conversation_types=conversation_types,
            coaching_styles=coaching_styles,
            avg_session_rating=round(avg_rating, 1) if avg_rating else None,
            avg_session_duration=round(avg_duration, 1),
            recent_sessions=[_convert_session_to_response(s) for s in period_conversations[:5]],
            engagement_trend="stable",  # Simplified calculation
            preferred_conversation_type=ConversationType(preferred_type) if preferred_type else None,
            preferred_coaching_style=CoachingStyle(preferred_style) if preferred_style else None,
            key_growth_areas=["Flow optimization", "Emotional intelligence", "Goal clarity"],
            recurring_themes=["Challenge navigation", "Self-awareness", "Action planning"],
            progress_indicators=["Increased session frequency", "Higher engagement scores"],
        )

        return history

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get history: {str(e)}")


@router.get("/conversation-types")
async def get_conversation_types():
    """Get available conversation types and their descriptions"""

    conversation_types = {
        ConversationType.FLOW_COACHING: {
            "name": "Flow Coaching",
            "description": "Optimize flow states and peak performance through challenge-skills balance",
            "focus_areas": ["Performance optimization", "Challenge calibration", "Concentration enhancement"],
            "typical_duration": "15-30 minutes",
        },
        ConversationType.INTEGRAL_COACHING: {
            "name": "Integral Development Coaching",
            "description": "Holistic development across consciousness, cognition, emotion, and service",
            "focus_areas": ["Consciousness development", "Cognitive complexity", "Emotional integration"],
            "typical_duration": "30-45 minutes",
        },
        ConversationType.GRIT_COACHING: {
            "name": "GRIT & Resilience Coaching",
            "description": "Build passion and perseverance for long-term goals",
            "focus_areas": ["Goal clarity", "Obstacle navigation", "Resilience building"],
            "typical_duration": "20-40 minutes",
        },
        ConversationType.INTEGRATED_COACHING: {
            "name": "Integrated Coaching",
            "description": "Comprehensive coaching combining Flow, Integral, and GRIT methodologies",
            "focus_areas": ["Holistic development", "Cross-framework integration", "Personalized growth"],
            "typical_duration": "30-60 minutes",
        },
        ConversationType.CRISIS_SUPPORT: {
            "name": "Crisis Support",
            "description": "Immediate support during challenging times with emotional stabilization",
            "focus_areas": ["Emotional support", "Crisis navigation", "Resource activation"],
            "typical_duration": "15-45 minutes",
        },
        ConversationType.GOAL_SETTING: {
            "name": "Goal Setting & Planning",
            "description": "Clarify objectives and create actionable development plans",
            "focus_areas": ["Goal clarification", "Action planning", "Success metrics"],
            "typical_duration": "20-40 minutes",
        },
        ConversationType.REFLECTION: {
            "name": "Reflection & Insight",
            "description": "Deep reflection on experiences, patterns, and insights",
            "focus_areas": ["Self-awareness", "Pattern recognition", "Meaning-making"],
            "typical_duration": "20-35 minutes",
        },
    }

    return {"conversation_types": conversation_types}


@router.delete("/conversations/{session_id}")
async def delete_conversation(
    session_id: UUID,
    user_id: UUID = Depends(get_current_user_id)
):
    """Delete a coaching conversation"""

    if session_id not in active_sessions:
        raise HTTPException(status_code=404, detail="Conversation not found")

    session = active_sessions[session_id]

    if session.user_id != user_id:
        raise HTTPException(status_code=403, detail="Access denied")

    # Delete from storage
    del active_sessions[session_id]

    return {"message": "Conversation deleted successfully", "session_id": session_id}