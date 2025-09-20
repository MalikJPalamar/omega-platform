"""
OMEGA Coaching Conversation Engine

Orchestrates AI coaching conversations by integrating assessment insights,
conversation context, and LLM responses into coherent coaching sessions.
"""

import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
from uuid import UUID, uuid4

import structlog

from app.models.coaching import (
    CoachingSession,
    Message,
    MessageRole,
    ConversationType,
    CoachingStyle,
    ConversationStatus,
    ConversationContext,
    ConversationAnalytics,
    ConversationSummary,
)
from app.models.assessment import AssessmentType
from app.services.coaching.llm_client import CoachingLLMClient, LLMConfig
from app.services.assessment.flow_engine import FlowAssessmentEngine
from app.services.assessment.integral_engine import IntegralAssessmentEngine
from app.services.assessment.grit_engine import GRITAssessmentEngine


logger = structlog.get_logger()


class ConversationEngine:
    """Main engine for managing coaching conversations"""

    def __init__(self, llm_config: LLMConfig):
        self.llm_client = CoachingLLMClient(llm_config)
        self.flow_engine = FlowAssessmentEngine()
        self.integral_engine = IntegralAssessmentEngine()
        self.grit_engine = GRITAssessmentEngine()

        # In-memory storage (replace with database in production)
        self.sessions = {}
        self.user_contexts = {}

    async def start_conversation(
        self,
        user_id: UUID,
        conversation_type: ConversationType,
        initial_context: Optional[Dict[str, Any]] = None,
        coaching_style: CoachingStyle = CoachingStyle.INTEGRATIVE
    ) -> CoachingSession:
        """Start a new coaching conversation"""

        # Create conversation context
        context = ConversationContext()
        if initial_context:
            context = ConversationContext(**initial_context)

        # Load user's latest assessment data
        await self._load_assessment_context(user_id, context)

        # Create new session
        session = CoachingSession(
            user_id=user_id,
            conversation_type=conversation_type,
            coaching_style=coaching_style,
            context=context,
            title=self._generate_session_title(conversation_type, context),
        )

        # Generate opening message
        opening_message = await self._generate_opening_message(session)

        # Add opening message to session
        coach_message = Message(
            conversation_id=session.id,
            role=MessageRole.COACH,
            content=opening_message.content,
            message_type="opening",
            coaching_intent=opening_message.coaching_intent,
            emotional_tone=opening_message.emotional_tone,
            model_used=opening_message.model_used,
            processing_time_ms=opening_message.processing_time_ms,
        )

        session.messages.append(coach_message)
        session.total_messages = 1
        session.coach_message_count = 1

        # Store session
        self.sessions[session.id] = session

        logger.info(
            "Coaching conversation started",
            user_id=user_id,
            session_id=session.id,
            conversation_type=conversation_type.value,
            coaching_style=coaching_style.value,
        )

        return session

    async def continue_conversation(
        self,
        session_id: UUID,
        user_message: str,
        user_id: Optional[UUID] = None
    ) -> Tuple[CoachingSession, Message]:
        """Continue an existing conversation with a new user message"""

        # Retrieve session
        if session_id not in self.sessions:
            raise ValueError(f"Session {session_id} not found")

        session = self.sessions[session_id]

        # Verify user access
        if user_id and session.user_id != user_id:
            raise ValueError("Access denied to this conversation")

        if session.status != ConversationStatus.ACTIVE:
            raise ValueError(f"Cannot continue {session.status} conversation")

        # Add user message to session
        user_msg = Message(
            conversation_id=session.id,
            role=MessageRole.USER,
            content=user_message,
            message_type="user_input",
        )
        session.messages.append(user_msg)
        session.user_message_count += 1
        session.total_messages += 1

        # Update context if needed
        await self._update_conversation_context(session, user_message)

        # Get assessment context for coaching
        assessment_context = await self._get_assessment_context(session.user_id)

        # Generate coaching response
        llm_response = await self.llm_client.generate_coaching_response(
            session, user_message, assessment_context
        )

        # Create coach message
        coach_msg = Message(
            conversation_id=session.id,
            role=MessageRole.COACH,
            content=llm_response.content,
            message_type="coaching_response",
            coaching_intent=llm_response.coaching_intent,
            emotional_tone=llm_response.emotional_tone,
            model_used=llm_response.model_used,
            processing_time_ms=llm_response.processing_time_ms,
            token_count=llm_response.token_count,
            confidence_score=llm_response.confidence_score,
        )

        session.messages.append(coach_msg)
        session.coach_message_count += 1
        session.total_messages += 1
        session.updated_at = datetime.utcnow()

        # Analyze conversation progress
        await self._analyze_conversation_progress(session)

        logger.info(
            "Conversation continued",
            session_id=session_id,
            user_message_length=len(user_message),
            coach_response_length=len(coach_msg.content),
            total_messages=session.total_messages,
        )

        return session, coach_msg

    async def end_conversation(
        self,
        session_id: UUID,
        user_id: Optional[UUID] = None,
        user_rating: Optional[int] = None
    ) -> ConversationSummary:
        """End a conversation and generate summary"""

        if session_id not in self.sessions:
            raise ValueError(f"Session {session_id} not found")

        session = self.sessions[session_id]

        if user_id and session.user_id != user_id:
            raise ValueError("Access denied to this conversation")

        # Update session status
        session.status = ConversationStatus.COMPLETED
        session.completed_at = datetime.utcnow()
        session.session_rating = user_rating

        # Calculate session duration
        if session.messages:
            session.session_duration_minutes = (
                session.completed_at - session.created_at
            ).total_seconds() / 60

        # Generate conversation summary
        summary = await self._generate_conversation_summary(session)

        # Generate analytics
        analytics = await self._generate_conversation_analytics(session)

        logger.info(
            "Conversation ended",
            session_id=session_id,
            duration_minutes=session.session_duration_minutes,
            total_messages=session.total_messages,
            user_rating=user_rating,
        )

        return summary

    async def get_conversation_history(
        self,
        user_id: UUID,
        limit: int = 10,
        conversation_type: Optional[ConversationType] = None
    ) -> List[CoachingSession]:
        """Get user's conversation history"""

        user_sessions = [
            session for session in self.sessions.values()
            if session.user_id == user_id
        ]

        if conversation_type:
            user_sessions = [
                session for session in user_sessions
                if session.conversation_type == conversation_type
            ]

        # Sort by creation date (newest first)
        user_sessions.sort(key=lambda x: x.created_at, reverse=True)

        return user_sessions[:limit]

    async def _load_assessment_context(self, user_id: UUID, context: ConversationContext):
        """Load user's latest assessment data into conversation context"""

        # This would typically query the database
        # For now, we'll simulate with empty context
        context.latest_flow_score = None
        context.latest_integral_scores = None
        context.latest_grit_score = None
        context.recent_insights = []
        context.active_goals = []

    async def _get_assessment_context(self, user_id: UUID) -> Dict[str, Any]:
        """Get comprehensive assessment context for coaching"""

        # In production, this would query the assessments database
        # For now, return empty context
        return {
            "flow_scores": None,
            "integral_scores": None,
            "grit_scores": None,
            "recent_insights": [],
            "current_challenge": None,
        }

    def _generate_session_title(
        self,
        conversation_type: ConversationType,
        context: ConversationContext
    ) -> str:
        """Generate a descriptive title for the coaching session"""

        base_titles = {
            ConversationType.FLOW_COACHING: "Flow State Optimization",
            ConversationType.INTEGRAL_COACHING: "Integral Development",
            ConversationType.GRIT_COACHING: "Resilience & Perseverance",
            ConversationType.INTEGRATED_COACHING: "Holistic Development",
            ConversationType.CRISIS_SUPPORT: "Crisis Support",
            ConversationType.GOAL_SETTING: "Goal Setting & Planning",
            ConversationType.REFLECTION: "Reflection & Insight",
        }

        base_title = base_titles.get(conversation_type, "Coaching Session")

        # Add context if available
        if context.current_challenge:
            return f"{base_title}: {context.current_challenge}"
        elif context.primary_development_focus:
            return f"{base_title}: {context.primary_development_focus}"
        else:
            return base_title

    async def _generate_opening_message(self, session: CoachingSession):
        """Generate an appropriate opening message for the conversation"""

        # Create initial context for opening message
        assessment_context = await self._get_assessment_context(session.user_id)

        # Use a simple opening prompt based on conversation type
        opening_prompts = {
            ConversationType.FLOW_COACHING: "I'm here to help you optimize your flow states and peak performance. What brings you to flow coaching today?",
            ConversationType.INTEGRAL_COACHING: "Welcome to integral coaching. I'm here to support your holistic development across all dimensions of growth. What aspect of your development feels most alive for you right now?",
            ConversationType.GRIT_COACHING: "I'm here to help you build resilience and perseverance for your long-term goals. What challenge or goal would you like to explore together?",
            ConversationType.INTEGRATED_COACHING: "Welcome! I'm here to provide integrated coaching that draws from Flow science, Integral theory, and GRIT methodology. What's on your mind today?",
            ConversationType.CRISIS_SUPPORT: "I'm here to provide support during difficult times. Take a moment to breathe, and share what's happening for you right now.",
            ConversationType.GOAL_SETTING: "Let's work together to clarify and structure your goals. What aspirations or objectives are calling for your attention?",
            ConversationType.REFLECTION: "This is a space for reflection and insight. What would you like to explore or reflect on today?",
        }

        initial_message = opening_prompts.get(
            session.conversation_type,
            "Welcome to your coaching session. How can I support you today?"
        )

        # Generate contextual opening using LLM
        try:
            return await self.llm_client.generate_coaching_response(
                session, initial_message, assessment_context
            )
        except Exception as e:
            logger.error("Failed to generate opening message", error=str(e))

            # Fallback to simple opening
            from app.services.coaching.llm_client import LLMResponse
            return LLMResponse(
                content=initial_message,
                model_used="fallback",
                processing_time_ms=0,
                token_count=0,
                confidence_score=0.5,
                coaching_intent="opening",
                emotional_tone="welcoming",
            )

    async def _update_conversation_context(self, session: CoachingSession, user_message: str):
        """Update conversation context based on user input"""

        # Simple keyword-based context updates
        message_lower = user_message.lower()

        # Detect current challenges
        if any(word in message_lower for word in ["struggling", "challenge", "difficult", "problem"]):
            # Extract potential challenge description (simplified)
            if len(user_message) > 20:
                session.context.current_challenge = user_message[:100] + "..." if len(user_message) > 100 else user_message

        # Detect energy/stress levels
        if "tired" in message_lower or "exhausted" in message_lower:
            session.context.energy_level = 2
        elif "energized" in message_lower or "motivated" in message_lower:
            session.context.energy_level = 4

        if "stressed" in message_lower or "overwhelmed" in message_lower:
            session.context.stress_level = 4
        elif "calm" in message_lower or "peaceful" in message_lower:
            session.context.stress_level = 2

    async def _analyze_conversation_progress(self, session: CoachingSession):
        """Analyze conversation progress and detect patterns"""

        if len(session.messages) < 4:  # Need some conversation to analyze
            return

        # Simple analysis of conversation themes
        recent_messages = session.messages[-6:]  # Last 6 messages
        content = " ".join([msg.content for msg in recent_messages])

        # Detect themes (simplified keyword analysis)
        themes = []
        if any(word in content.lower() for word in ["goal", "objective", "target", "aim"]):
            themes.append("goal_setting")
        if any(word in content.lower() for word in ["emotion", "feeling", "sad", "angry", "joy"]):
            themes.append("emotional_processing")
        if any(word in content.lower() for word in ["pattern", "habit", "routine", "behavior"]):
            themes.append("pattern_recognition")
        if any(word in content.lower() for word in ["insight", "realize", "understand", "clarity"]):
            themes.append("insight_development")

        # Update session with detected themes
        if themes and hasattr(session, 'conversation_themes'):
            session.conversation_themes = themes

        # Check if conversation should naturally conclude
        if len(session.messages) > 20:  # Long conversation
            recent_coach_messages = [
                msg for msg in recent_messages
                if msg.role == MessageRole.COACH
            ]
            if any("wrap up" in msg.content.lower() or "conclude" in msg.content.lower()
                   for msg in recent_coach_messages):
                # Suggest wrapping up the conversation
                logger.info("Long conversation detected, may need conclusion", session_id=session.id)

    async def _generate_conversation_summary(self, session: CoachingSession) -> ConversationSummary:
        """Generate a comprehensive conversation summary"""

        # Use LLM to generate summary
        summary_text = await self.llm_client.generate_conversation_summary(session)

        # Extract key components (simplified parsing)
        summary = ConversationSummary(
            conversation_id=session.id,
            user_id=session.user_id,
            executive_summary=summary_text,
            key_topics_discussed=self._extract_topics(session),
            main_insights=self._extract_insights(session),
            recommended_actions=self._extract_actions(session),
            session_effectiveness=self._calculate_session_effectiveness(session),
            user_engagement_level=self._calculate_user_engagement(session),
            coaching_quality_score=self._calculate_coaching_quality(session),
        )

        return summary

    async def _generate_conversation_analytics(self, session: CoachingSession) -> ConversationAnalytics:
        """Generate detailed analytics for the conversation"""

        # Calculate metrics
        total_duration = session.session_duration_minutes or 0
        message_count = len(session.messages)
        user_messages = [msg for msg in session.messages if msg.role == MessageRole.USER]
        coach_messages = [msg for msg in session.messages if msg.role == MessageRole.COACH]

        # Calculate average response time (simplified)
        avg_response_time = 30.0  # Default 30 seconds

        analytics = ConversationAnalytics(
            conversation_id=session.id,
            user_id=session.user_id,
            total_duration_minutes=total_duration,
            message_count=message_count,
            avg_response_time_seconds=avg_response_time,
            dominant_themes=self._extract_topics(session),
            coaching_effectiveness_score=self._calculate_session_effectiveness(session),
            user_satisfaction=session.session_rating,
        )

        return analytics

    def _extract_topics(self, session: CoachingSession) -> List[str]:
        """Extract main topics from conversation (simplified)"""
        # In production, this would use more sophisticated NLP
        topics = []
        content = " ".join([msg.content for msg in session.messages])

        if "goal" in content.lower():
            topics.append("goal_setting")
        if "flow" in content.lower():
            topics.append("flow_states")
        if "challenge" in content.lower():
            topics.append("challenge_navigation")
        if "relationship" in content.lower():
            topics.append("relationships")

        return topics[:5]  # Return top 5 topics

    def _extract_insights(self, session: CoachingSession) -> List[str]:
        """Extract key insights from conversation"""
        # Simplified insight extraction
        insights = []
        for msg in session.messages:
            if msg.role == MessageRole.COACH and msg.coaching_intent == "insight_sharing":
                if len(msg.content) > 50:  # Substantial insight
                    insights.append(msg.content[:200] + "..." if len(msg.content) > 200 else msg.content)

        return insights[:3]  # Return top 3 insights

    def _extract_actions(self, session: CoachingSession) -> List[str]:
        """Extract recommended actions from conversation"""
        actions = []
        for msg in session.messages:
            if msg.role == MessageRole.COACH and msg.coaching_intent == "action_guidance":
                if len(msg.content) > 30:
                    actions.append(msg.content[:150] + "..." if len(msg.content) > 150 else msg.content)

        return actions[:5]  # Return top 5 actions

    def _calculate_session_effectiveness(self, session: CoachingSession) -> float:
        """Calculate overall session effectiveness (0-1)"""
        # Simplified calculation based on multiple factors
        base_score = 0.5

        # Message balance (good back-and-forth)
        if session.user_message_count > 0 and session.coach_message_count > 0:
            balance_ratio = min(session.user_message_count, session.coach_message_count) / max(session.user_message_count, session.coach_message_count)
            base_score += balance_ratio * 0.2

        # Session length (not too short, not too long)
        if 5 <= session.total_messages <= 25:
            base_score += 0.2

        # User rating if available
        if session.session_rating:
            base_score += (session.session_rating / 5.0) * 0.3

        return min(1.0, base_score)

    def _calculate_user_engagement(self, session: CoachingSession) -> float:
        """Calculate user engagement level (0-1)"""
        if session.user_message_count == 0:
            return 0.0

        # Calculate average user message length
        user_messages = [msg for msg in session.messages if msg.role == MessageRole.USER]
        avg_length = sum(len(msg.content) for msg in user_messages) / len(user_messages)

        # Engagement based on message length and frequency
        length_score = min(1.0, avg_length / 100)  # Normalize around 100 chars
        frequency_score = min(1.0, len(user_messages) / 10)  # Normalize around 10 messages

        return (length_score + frequency_score) / 2

    def _calculate_coaching_quality(self, session: CoachingSession) -> float:
        """Calculate coaching quality score (0-1)"""
        coach_messages = [msg for msg in session.messages if msg.role == MessageRole.COACH]

        if not coach_messages:
            return 0.0

        # Quality based on confidence scores and coaching intent diversity
        avg_confidence = sum(msg.confidence_score or 0.5 for msg in coach_messages) / len(coach_messages)

        # Intent diversity (good coaches use multiple techniques)
        unique_intents = len(set(msg.coaching_intent for msg in coach_messages if msg.coaching_intent))
        intent_diversity = min(1.0, unique_intents / 4)  # Normalize around 4 different intents

        return (avg_confidence + intent_diversity) / 2

    async def close(self):
        """Close the conversation engine and cleanup resources"""
        await self.llm_client.close()
        logger.info("Conversation engine closed")