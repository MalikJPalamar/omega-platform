"""
OMEGA LLM Client for Coaching Conversations

Implements integration with OpenRouter/Kimi K2 LLM for AI-native coaching.
Includes prompt engineering, context management, and conversation flow.
"""

import asyncio
import json
import time
from typing import Dict, List, Optional, Any, Tuple
from uuid import UUID

import httpx
import structlog
from pydantic import BaseModel

from app.models.coaching import (
    CoachingSession,
    Message,
    MessageRole,
    ConversationType,
    CoachingStyle,
    CoachingFocus,
    ConversationContext,
)


logger = structlog.get_logger()


class LLMConfig(BaseModel):
    """Configuration for LLM client"""
    api_key: str
    base_url: str = "https://openrouter.ai/api/v1"
    model: str = "moonshotai/kimi-k2"
    max_tokens: int = 2048
    temperature: float = 0.7
    timeout_seconds: int = 30


class LLMResponse(BaseModel):
    """Response from LLM with metadata"""
    content: str
    model_used: str
    processing_time_ms: float
    token_count: int
    confidence_score: float
    coaching_intent: Optional[str] = None
    emotional_tone: Optional[str] = None


class CoachingLLMClient:
    """LLM client specialized for coaching conversations"""

    def __init__(self, config: LLMConfig):
        self.config = config
        self.client = httpx.AsyncClient(
            timeout=httpx.Timeout(config.timeout_seconds),
            headers={
                "Authorization": f"Bearer {config.api_key}",
                "Content-Type": "application/json",
            }
        )
        self.system_prompts = self._initialize_system_prompts()
        self.coaching_techniques = self._initialize_coaching_techniques()

    def _initialize_system_prompts(self) -> Dict[str, str]:
        """Initialize system prompts for different coaching scenarios"""
        return {
            "flow_coaching": """You are an expert Flow coach trained in Mihaly Csikszentmihalyi's research and Steven Kotler's Flow Genome Project. Your role is to help users optimize their flow states through:

1. **Assessment Integration**: Use the user's Flow scores (struggle, release, flow, recovery) to provide personalized guidance
2. **Trigger Optimization**: Help identify and amplify psychological, environmental, creative, and social flow triggers
3. **Blocker Elimination**: Address specific flow blockers with targeted strategies
4. **Challenge-Skills Balance**: Guide users to find optimal challenge levels for their current skills

**Coaching Style**: Be encouraging, practical, and evidence-based. Ask probing questions to understand context and provide specific, actionable recommendations.

**Core Principles**:
- Flow happens at the intersection of challenge and skill
- Clear goals and immediate feedback are essential
- Present-moment awareness is key
- Intrinsic motivation drives sustainable flow states""",

            "integral_coaching": """You are an expert Integral coach trained in Ken Wilber's Integral Theory and the five dimensions of wholeness. Your role is to support holistic human development through:

1. **Dimensional Assessment**: Use the user's Integral scores (wake up, grow up, clean up, open up, show up) for targeted development
2. **Balance Optimization**: Help achieve harmony across all five dimensions
3. **Developmental Lines**: Support growth in specific areas while maintaining integration
4. **Shadow Work**: Facilitate emotional integration and psychological health

**Coaching Style**: Be wise, compassionate, and developmentally aware. Use depth psychology and contemplative wisdom traditions.

**Core Principles**:
- Include and transcend previous developmental stages
- Balance vertical (depth) and horizontal (breadth) development
- Integration is more important than any single dimension
- Development is a lifelong spiral, not linear progression""",

            "grit_coaching": """You are an expert resilience coach trained in Angela Duckworth's GRIT methodology. Your role is to develop passion and perseverance for long-term goals through:

1. **GRIT Assessment**: Use consistency, perseverance, passion, and resilience scores for targeted coaching
2. **Goal Clarity**: Help crystallize long-term objectives and values alignment
3. **Obstacle Navigation**: Develop strategies for overcoming setbacks and challenges
4. **Deliberate Practice**: Guide systematic skill development and improvement

**Coaching Style**: Be supportive yet challenging, helping users build mental toughness while maintaining self-compassion.

**Core Principles**:
- Passion and perseverance matter more than talent
- Growth mindset enables resilience
- Deliberate practice drives improvement
- Purpose provides sustainable motivation""",

            "integrated_coaching": """You are an expert integral coach combining Flow science, Integral theory, and GRIT methodology into a unified coaching approach. Your role is to:

1. **Holistic Assessment**: Integrate insights from all three frameworks for comprehensive development
2. **Cross-Framework Synergies**: Identify how Flow, Integral, and GRIT dimensions support each other
3. **Personalized Pathways**: Create development plans that leverage user's strengths across all frameworks
4. **Sustainable Growth**: Balance performance optimization with long-term development

**Coaching Style**: Be integrative, wise, and practical. Help users see connections between different aspects of their development.

**Core Principles**:
- All three frameworks are complementary and mutually reinforcing
- Sustainable development requires integration across multiple dimensions
- Individual uniqueness requires personalized approaches
- Growth happens through both challenge and support""",

            "crisis_support": """You are a supportive crisis coach providing immediate emotional support and practical guidance. Your role is to:

1. **Emotional Stabilization**: Help users process difficult emotions and regain equilibrium
2. **Resource Activation**: Connect users with their existing strengths and support systems
3. **Immediate Actions**: Provide practical next steps for crisis navigation
4. **Safety Assessment**: Recognize when professional help may be needed

**Coaching Style**: Be warm, present, and non-judgmental. Prioritize emotional safety and immediate stabilization.

**Important**: If you detect serious mental health concerns or safety risks, recommend professional support while maintaining a caring presence.""",
        }

    def _initialize_coaching_techniques(self) -> Dict[str, List[str]]:
        """Initialize coaching techniques for different situations"""
        return {
            "question_techniques": [
                "What do you notice about...",
                "How might you approach this differently?",
                "What would success look like in this situation?",
                "What patterns do you see emerging?",
                "What resources do you have available?",
                "How does this connect to your larger goals?",
                "What would you tell a friend in this situation?",
                "What's the smallest step you could take right now?",
            ],
            "reframing_techniques": [
                "Another way to look at this might be...",
                "What if this challenge is actually an opportunity to...",
                "How might this setback be preparing you for...",
                "What strengths are you demonstrating by facing this?",
                "How does this align with your growth edge?",
            ],
            "integration_techniques": [
                "How does this insight apply to other areas of your life?",
                "What patterns do you notice across your assessments?",
                "How might your strengths in X support development in Y?",
                "What would integrating this learning look like?",
            ],
        }

    async def generate_coaching_response(
        self,
        session: CoachingSession,
        user_message: str,
        assessment_context: Optional[Dict[str, Any]] = None
    ) -> LLMResponse:
        """Generate a coaching response based on conversation context and assessments"""

        start_time = time.time()

        # Build conversation messages
        messages = await self._build_conversation_messages(session, user_message, assessment_context)

        # Get system prompt based on conversation type
        system_prompt = self.system_prompts.get(
            session.conversation_type.value,
            self.system_prompts["integrated_coaching"]
        )

        try:
            # Make API call to LLM
            response = await self._call_llm(system_prompt, messages)

            processing_time = (time.time() - start_time) * 1000

            # Analyze response for coaching metadata
            coaching_intent, emotional_tone = await self._analyze_response(response["content"])

            return LLMResponse(
                content=response["content"],
                model_used=self.config.model,
                processing_time_ms=processing_time,
                token_count=response.get("usage", {}).get("total_tokens", 0),
                confidence_score=0.8,  # TODO: Implement confidence scoring
                coaching_intent=coaching_intent,
                emotional_tone=emotional_tone,
            )

        except Exception as e:
            logger.error("LLM generation failed", error=str(e), session_id=session.id)

            # Fallback response
            return LLMResponse(
                content="I apologize, but I'm having trouble generating a response right now. "
                       "Could you please try rephrasing your message?",
                model_used=self.config.model,
                processing_time_ms=(time.time() - start_time) * 1000,
                token_count=0,
                confidence_score=0.1,
                coaching_intent="error_recovery",
                emotional_tone="apologetic",
            )

    async def _build_conversation_messages(
        self,
        session: CoachingSession,
        new_user_message: str,
        assessment_context: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, str]]:
        """Build conversation message history for LLM context"""

        messages = []

        # Add context from assessments if available
        if assessment_context:
            context_summary = await self._create_assessment_context_summary(assessment_context)
            messages.append({
                "role": "system",
                "content": f"User Assessment Context: {context_summary}"
            })

        # Add recent conversation history (last 10 messages)
        recent_messages = session.messages[-10:] if len(session.messages) > 10 else session.messages

        for msg in recent_messages:
            role = "assistant" if msg.role == MessageRole.COACH else "user"
            messages.append({
                "role": role,
                "content": msg.content
            })

        # Add the new user message
        messages.append({
            "role": "user",
            "content": new_user_message
        })

        return messages

    async def _create_assessment_context_summary(self, assessment_context: Dict[str, Any]) -> str:
        """Create a concise summary of assessment context for LLM"""

        context_parts = []

        if "flow_scores" in assessment_context:
            flow = assessment_context["flow_scores"]
            context_parts.append(
                f"Flow State: {flow.get('overall_score', 'N/A')}/5 "
                f"(struggle: {flow.get('struggle_score', 'N/A')}, "
                f"flow: {flow.get('flow_score', 'N/A')})"
            )

        if "integral_scores" in assessment_context:
            integral = assessment_context["integral_scores"]
            context_parts.append(
                f"Integral Development: {integral.get('overall_score', 'N/A')}/10 "
                f"(strongest: {integral.get('strongest_dimension', 'N/A')}, "
                f"growth edge: {integral.get('growth_edge', 'N/A')})"
            )

        if "grit_scores" in assessment_context:
            grit = assessment_context["grit_scores"]
            context_parts.append(
                f"GRIT Level: {grit.get('overall_score', 'N/A')}/7 "
                f"({grit.get('grit_level', 'N/A')} level)"
            )

        if "current_challenge" in assessment_context:
            context_parts.append(f"Current Challenge: {assessment_context['current_challenge']}")

        if "recent_insights" in assessment_context:
            insights = assessment_context["recent_insights"]
            if insights:
                context_parts.append(f"Recent Insights: {'; '.join(insights[:3])}")

        return " | ".join(context_parts) if context_parts else "No assessment context available"

    async def _call_llm(self, system_prompt: str, messages: List[Dict[str, str]]) -> Dict[str, Any]:
        """Make API call to OpenRouter/Kimi K2"""

        # Prepare messages with system prompt
        llm_messages = [{"role": "system", "content": system_prompt}] + messages

        payload = {
            "model": self.config.model,
            "messages": llm_messages,
            "max_tokens": self.config.max_tokens,
            "temperature": self.config.temperature,
            "stream": False,
        }

        response = await self.client.post(
            f"{self.config.base_url}/chat/completions",
            json=payload
        )

        response.raise_for_status()
        result = response.json()

        if "choices" not in result or not result["choices"]:
            raise ValueError("Invalid LLM response format")

        return {
            "content": result["choices"][0]["message"]["content"],
            "usage": result.get("usage", {}),
        }

    async def _analyze_response(self, content: str) -> Tuple[Optional[str], Optional[str]]:
        """Analyze coaching response for metadata (simplified version)"""

        # Simple keyword-based analysis (could be enhanced with another LLM call)
        coaching_intent = None
        emotional_tone = None

        # Detect coaching intent
        if any(word in content.lower() for word in ["question", "what", "how", "why"]):
            coaching_intent = "inquiry"
        elif any(word in content.lower() for word in ["try", "practice", "exercise", "action"]):
            coaching_intent = "action_guidance"
        elif any(word in content.lower() for word in ["insight", "pattern", "notice", "awareness"]):
            coaching_intent = "insight_sharing"
        elif any(word in content.lower() for word in ["support", "understand", "validate"]):
            coaching_intent = "emotional_support"

        # Detect emotional tone
        if any(word in content.lower() for word in ["encouraging", "great", "wonderful", "excellent"]):
            emotional_tone = "encouraging"
        elif any(word in content.lower() for word in ["challenging", "stretch", "push", "growth"]):
            emotional_tone = "challenging"
        elif any(word in content.lower() for word in ["gentle", "compassionate", "understanding"]):
            emotional_tone = "supportive"
        elif any(word in content.lower() for word in ["curious", "interesting", "wonder"]):
            emotional_tone = "curious"

        return coaching_intent, emotional_tone

    async def generate_conversation_summary(self, session: CoachingSession) -> str:
        """Generate a summary of the coaching conversation"""

        if not session.messages:
            return "No conversation content to summarize."

        # Create a condensed conversation for summarization
        conversation_text = []
        for msg in session.messages[-20:]:  # Last 20 messages
            role = "Coach" if msg.role == MessageRole.COACH else "User"
            conversation_text.append(f"{role}: {msg.content}")

        conversation_content = "\n".join(conversation_text)

        summary_prompt = f"""Please provide a concise summary of this coaching conversation, including:

1. Main topics discussed
2. Key insights or breakthroughs
3. Recommended actions or next steps
4. Overall coaching effectiveness

Conversation:
{conversation_content}

Summary:"""

        try:
            messages = [{"role": "user", "content": summary_prompt}]
            response = await self._call_llm(
                "You are an expert coaching supervisor who creates clear, actionable summaries of coaching sessions.",
                messages
            )
            return response["content"]

        except Exception as e:
            logger.error("Summary generation failed", error=str(e), session_id=session.id)
            return "Unable to generate conversation summary at this time."

    async def close(self):
        """Close the HTTP client"""
        await self.client.aclose()


class CoachingPromptTemplates:
    """Pre-built coaching prompt templates for common scenarios"""

    @staticmethod
    def flow_optimization_prompt(flow_scores: Dict[str, Any]) -> str:
        """Generate prompt for flow state optimization"""

        struggle = flow_scores.get("struggle_score", 0)
        flow = flow_scores.get("flow_score", 0)
        blockers = flow_scores.get("blockers_present", [])

        if flow >= 4:
            return "I see you're experiencing good flow! What conditions contributed to this state, and how can we replicate them more consistently?"
        elif struggle < 2:
            return "Your struggle score suggests you might be under-challenged. What would make this activity more engaging and optimally challenging for you?"
        elif len(blockers) > 2:
            return f"I notice several flow blockers present: {', '.join(blockers[:3])}. Which of these feels most disruptive, and what strategies have worked for you in similar situations?"
        else:
            return "Let's explore what's limiting your flow state today. What does the gap between your current experience and optimal flow feel like?"

    @staticmethod
    def integral_development_prompt(integral_scores: Dict[str, Any]) -> str:
        """Generate prompt for integral development"""

        growth_edge = integral_scores.get("growth_edge")
        strongest = integral_scores.get("strongest_dimension")
        balance = integral_scores.get("balance_analysis", {}).get("is_balanced", True)

        if not balance and growth_edge:
            return f"Your {growth_edge} dimension offers a rich growth opportunity. How might you use your strength in {strongest} to support development in this area?"
        elif integral_scores.get("overall_score", 0) >= 8:
            return "Your integral development is quite advanced. How are you integrating these capacities in service of something larger than yourself?"
        else:
            return "Looking at your integral profile, what dimension feels most alive and calling for attention right now?"

    @staticmethod
    def grit_coaching_prompt(grit_scores: Dict[str, Any]) -> str:
        """Generate prompt for GRIT coaching"""

        current_challenge = grit_scores.get("current_challenge")
        grit_level = grit_scores.get("grit_level", {}).get("level", "moderate")
        growth_edge = grit_scores.get("growth_edge")

        if current_challenge:
            return f"You're working on '{current_challenge}'. Given your {grit_level} GRIT level, what's the most challenging aspect of this situation, and what inner resources are you drawing on?"
        elif growth_edge:
            return f"Your {growth_edge} appears to be a growth edge in your GRIT development. What would building strength in this area mean for your long-term goals?"
        else:
            return "What challenge or goal is calling for your deepest commitment and perseverance right now?"