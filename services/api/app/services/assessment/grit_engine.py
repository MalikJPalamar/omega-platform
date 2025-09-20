"""
GRIT Assessment Engine

Implements GRIT (Growth, Resilience, Intrinsic motivation, Tenacity) assessment framework
based on Angela Duckworth's research on passion and perseverance for long-term goals.
"""

import statistics
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from uuid import UUID

from app.models.assessment import (
    GRITAssessment,
    GRITDimension,
    AssessmentInsight,
    DevelopmentPattern,
)


class GRITAssessmentEngine:
    """GRIT assessment and resilience coaching engine"""

    # GRIT level thresholds (1-7 scale following Duckworth's research)
    GRIT_LEVELS = {
        "low": (1.0, 2.5),
        "moderate": (2.6, 3.5),
        "high": (3.6, 4.5),
        "exceptional": (4.6, 7.0),
    }

    # Component importance weights for overall GRIT
    COMPONENT_WEIGHTS = {
        GRITDimension.CONSISTENCY: 0.25,    # Consistency of interests
        GRITDimension.PERSEVERANCE: 0.30,   # Perseverance of effort (highest weight)
        GRITDimension.PASSION: 0.25,        # Passion for long-term goals
        GRITDimension.RESILIENCE: 0.20,     # Resilience in face of failure
    }

    # Resilience indicators and their impact multipliers
    RESILIENCE_FACTORS = {
        "challenge_duration_short": 0.8,     # < 7 days
        "challenge_duration_medium": 1.0,    # 7-30 days
        "challenge_duration_long": 1.3,      # > 30 days
        "previous_challenges_few": 0.9,      # < 3 similar challenges
        "previous_challenges_many": 1.2,     # > 3 similar challenges
        "support_systems_weak": 0.8,         # < 2 support systems
        "support_systems_strong": 1.1,       # > 2 support systems
        "coping_strategies_limited": 0.9,    # < 3 strategies
        "coping_strategies_diverse": 1.1,    # > 3 strategies
    }

    def __init__(self):
        self.grit_descriptors = self._initialize_grit_descriptors()
        self.coaching_strategies = self._initialize_coaching_strategies()

    def _initialize_grit_descriptors(self) -> Dict[str, Dict[str, str]]:
        """Initialize GRIT level descriptors for coaching context"""
        return {
            "low": {
                "general": "Developing foundational resilience and goal clarity",
                "focus": "Building basic persistence habits and identifying core interests",
                "challenge": "May struggle with long-term commitment and setback recovery",
            },
            "moderate": {
                "general": "Showing solid persistence with room for growth in passion",
                "focus": "Strengthening goal clarity and developing resilience strategies",
                "challenge": "Balancing multiple interests while maintaining long-term focus",
            },
            "high": {
                "general": "Strong passion and perseverance for meaningful goals",
                "focus": "Optimizing performance and helping others develop GRIT",
                "challenge": "Maintaining balance and avoiding burnout from high drive",
            },
            "exceptional": {
                "general": "Exemplary passion and perseverance, likely achieving significant goals",
                "focus": "Mentoring others and taking on transformational challenges",
                "challenge": "Ensuring sustainable practices and continued growth",
            },
        }

    def _initialize_coaching_strategies(self) -> Dict[GRITDimension, Dict[str, List[str]]]:
        """Initialize coaching strategies for each GRIT dimension"""
        return {
            GRITDimension.CONSISTENCY: {
                "low": [
                    "Explore your core values and interests through journaling",
                    "Try the 'passion compass' exercise to identify consistent themes",
                    "Notice patterns in what energizes you across different activities",
                    "Reduce decision fatigue by establishing routines",
                ],
                "moderate": [
                    "Create a personal mission statement to guide decisions",
                    "Practice saying 'no' to opportunities that don't align with core goals",
                    "Regularly review and refine your long-term objectives",
                    "Develop rituals that reconnect you with your deeper purpose",
                ],
                "high": [
                    "Help others clarify their interests and values",
                    "Take on leadership roles aligned with your passions",
                    "Expand your impact while maintaining focus on core mission",
                    "Share your journey to inspire consistency in others",
                ],
            },
            GRITDimension.PERSEVERANCE: {
                "low": [
                    "Start with small, achievable goals to build confidence",
                    "Practice the 'two-day rule' - never give up two days in a row",
                    "Celebrate small wins and progress markers",
                    "Find accountability partners or mentors",
                ],
                "moderate": [
                    "Develop systematic approaches to overcome obstacles",
                    "Practice reframing setbacks as learning opportunities",
                    "Create detailed action plans with backup strategies",
                    "Build stamina through progressively challenging tasks",
                ],
                "high": [
                    "Mentor others in developing persistence strategies",
                    "Take on increasingly complex, long-term challenges",
                    "Document and share your perseverance methods",
                    "Balance high effort with strategic rest and recovery",
                ],
            },
            GRITDimension.PASSION: {
                "low": [
                    "Experiment with different activities to discover interests",
                    "Connect with people who are passionate about their work",
                    "Reflect on moments when you felt most alive and engaged",
                    "Practice mindfulness to notice what naturally draws your attention",
                ],
                "moderate": [
                    "Deepen your knowledge and skills in areas of interest",
                    "Connect your interests to larger purposes and impact",
                    "Find communities of practice around your passions",
                    "Set learning goals alongside performance goals",
                ],
                "high": [
                    "Share your passion to inspire others",
                    "Contribute to advancing knowledge in your field",
                    "Integrate multiple passions into a coherent life mission",
                    "Balance passion with practical considerations and relationships",
                ],
            },
            GRITDimension.RESILIENCE: {
                "low": [
                    "Develop basic stress management and self-care practices",
                    "Learn to identify and challenge negative thought patterns",
                    "Build a support network of trusted friends and mentors",
                    "Practice self-compassion when facing setbacks",
                ],
                "moderate": [
                    "Develop multiple coping strategies for different types of challenges",
                    "Practice post-traumatic growth mindset",
                    "Learn from others who have overcome similar challenges",
                    "Build emotional regulation skills through mindfulness",
                ],
                "high": [
                    "Support others through their difficult times",
                    "Take on challenges that serve larger purposes",
                    "Share resilience strategies and lessons learned",
                    "Model healthy boundaries while maintaining high performance",
                ],
            },
        }

    def calculate_grit_scores(self, assessment: GRITAssessment) -> Dict[str, any]:
        """Calculate comprehensive GRIT scores and analysis"""

        # Individual dimension scores
        dimension_scores = {
            GRITDimension.CONSISTENCY: assessment.consistency_score,
            GRITDimension.PERSEVERANCE: assessment.perseverance_score,
            GRITDimension.PASSION: assessment.passion_score,
            GRITDimension.RESILIENCE: assessment.resilience_score,
        }

        # Weighted overall GRIT score
        overall_grit = sum(
            score * self.COMPONENT_WEIGHTS[dimension]
            for dimension, score in dimension_scores.items()
        )

        # Determine GRIT level
        grit_level = self._determine_grit_level(overall_grit)

        # Context-adjusted resilience analysis
        resilience_analysis = self._analyze_resilience_context(assessment)

        # Challenge readiness assessment
        challenge_readiness = self._assess_challenge_readiness(dimension_scores, assessment)

        # Growth potential analysis
        growth_potential = self._analyze_growth_potential(dimension_scores)

        return {
            "dimension_scores": dimension_scores,
            "overall_grit_score": round(overall_grit, 2),
            "grit_level": grit_level,
            "resilience_analysis": resilience_analysis,
            "challenge_readiness": challenge_readiness,
            "growth_potential": growth_potential,
            "strongest_dimension": max(dimension_scores, key=dimension_scores.get),
            "growth_edge": min(dimension_scores, key=dimension_scores.get),
        }

    def _determine_grit_level(self, grit_score: float) -> Dict[str, any]:
        """Determine GRIT level and associated characteristics"""
        for level, (min_score, max_score) in self.GRIT_LEVELS.items():
            if min_score <= grit_score <= max_score:
                return {
                    "level": level,
                    "score": grit_score,
                    "descriptor": self.grit_descriptors[level]["general"],
                    "focus_area": self.grit_descriptors[level]["focus"],
                    "potential_challenge": self.grit_descriptors[level]["challenge"],
                }

        return {
            "level": "undefined",
            "score": grit_score,
            "descriptor": "Score outside expected range",
            "focus_area": "Reassess scoring accuracy",
            "potential_challenge": "Inconsistent assessment responses",
        }

    def _analyze_resilience_context(self, assessment: GRITAssessment) -> Dict[str, any]:
        """Analyze resilience in context of current challenge"""
        base_resilience = assessment.resilience_score

        # Context multipliers
        multipliers = []

        # Challenge duration impact
        if assessment.challenge_duration_days:
            if assessment.challenge_duration_days < 7:
                multipliers.append(self.RESILIENCE_FACTORS["challenge_duration_short"])
            elif assessment.challenge_duration_days <= 30:
                multipliers.append(self.RESILIENCE_FACTORS["challenge_duration_medium"])
            else:
                multipliers.append(self.RESILIENCE_FACTORS["challenge_duration_long"])

        # Previous experience impact
        if assessment.previous_similar_challenges:
            if len(assessment.previous_similar_challenges) < 3:
                multipliers.append(self.RESILIENCE_FACTORS["previous_challenges_few"])
            else:
                multipliers.append(self.RESILIENCE_FACTORS["previous_challenges_many"])

        # Support systems impact
        if assessment.support_systems:
            if len(assessment.support_systems) < 2:
                multipliers.append(self.RESILIENCE_FACTORS["support_systems_weak"])
            else:
                multipliers.append(self.RESILIENCE_FACTORS["support_systems_strong"])

        # Coping strategies impact
        if assessment.coping_strategies:
            if len(assessment.coping_strategies) < 3:
                multipliers.append(self.RESILIENCE_FACTORS["coping_strategies_limited"])
            else:
                multipliers.append(self.RESILIENCE_FACTORS["coping_strategies_diverse"])

        # Calculate context-adjusted resilience
        overall_multiplier = statistics.mean(multipliers) if multipliers else 1.0
        adjusted_resilience = min(7.0, base_resilience * overall_multiplier)

        return {
            "base_resilience": base_resilience,
            "context_multiplier": round(overall_multiplier, 2),
            "adjusted_resilience": round(adjusted_resilience, 2),
            "resilience_factors": {
                "challenge_duration": assessment.challenge_duration_days,
                "previous_experience": len(assessment.previous_similar_challenges or []),
                "support_systems": len(assessment.support_systems or []),
                "coping_strategies": len(assessment.coping_strategies or []),
            },
        }

    def _assess_challenge_readiness(self, scores: Dict[GRITDimension, int], assessment: GRITAssessment) -> Dict[str, any]:
        """Assess readiness for taking on new challenges"""

        # Base readiness from GRIT scores
        base_readiness = statistics.mean(scores.values())

        # Readiness factors
        readiness_factors = []

        # Current challenge load
        if assessment.current_challenge:
            if assessment.challenge_duration_days and assessment.challenge_duration_days > 30:
                readiness_factors.append("managing_long_term_challenge")
            else:
                readiness_factors.append("managing_current_challenge")
        else:
            readiness_factors.append("available_for_new_challenge")

        # Resource availability
        if len(assessment.support_systems or []) >= 2:
            readiness_factors.append("strong_support_network")

        if len(assessment.coping_strategies or []) >= 3:
            readiness_factors.append("diverse_coping_strategies")

        # Calculate readiness level
        readiness_modifiers = {
            "managing_long_term_challenge": -0.5,
            "managing_current_challenge": -0.2,
            "available_for_new_challenge": 0.3,
            "strong_support_network": 0.2,
            "diverse_coping_strategies": 0.2,
        }

        readiness_adjustment = sum(readiness_modifiers.get(factor, 0) for factor in readiness_factors)
        overall_readiness = max(1.0, min(7.0, base_readiness + readiness_adjustment))

        return {
            "base_readiness": round(base_readiness, 2),
            "readiness_factors": readiness_factors,
            "overall_readiness": round(overall_readiness, 2),
            "recommendation": self._get_challenge_readiness_recommendation(overall_readiness),
        }

    def _analyze_growth_potential(self, scores: Dict[GRITDimension, int]) -> Dict[str, any]:
        """Analyze potential for GRIT development"""

        # Identify dimension with most growth potential (lowest score)
        growth_edge = min(scores, key=scores.get)
        growth_edge_score = scores[growth_edge]

        # Calculate growth ceiling (how much room for improvement)
        growth_ceiling = 7 - growth_edge_score

        # Identify leverage dimensions (strengths that can support growth)
        leverage_dimensions = [
            dim for dim, score in scores.items()
            if score >= statistics.mean(scores.values()) + 0.5 and dim != growth_edge
        ]

        # Calculate development priority
        dimension_gaps = {dim: 7 - score for dim, score in scores.items()}
        priority_order = sorted(dimension_gaps.items(), key=lambda x: x[1], reverse=True)

        return {
            "growth_edge": growth_edge,
            "growth_ceiling": growth_ceiling,
            "leverage_dimensions": leverage_dimensions,
            "development_priorities": [dim.value for dim, gap in priority_order],
            "balanced_development": max(scores.values()) - min(scores.values()) <= 2,
        }

    def _get_challenge_readiness_recommendation(self, readiness_score: float) -> str:
        """Get recommendation based on challenge readiness"""
        if readiness_score >= 5.5:
            return "Ready for significant new challenges"
        elif readiness_score >= 4.0:
            return "Ready for moderate new challenges"
        elif readiness_score >= 3.0:
            return "Focus on current challenges before taking on new ones"
        else:
            return "Build foundational resilience before new challenges"

    def generate_insights(self, assessment: GRITAssessment, grit_scores: Dict) -> List[AssessmentInsight]:
        """Generate actionable insights from GRIT assessment"""
        insights = []

        # Overall GRIT insight
        insights.append(self._generate_overall_grit_insight(assessment, grit_scores))

        # Growth edge insight
        growth_edge = grit_scores["growth_edge"]
        insights.append(self._generate_growth_edge_insight(assessment, growth_edge, grit_scores))

        # Challenge readiness insight
        readiness = grit_scores["challenge_readiness"]
        insights.append(self._generate_challenge_readiness_insight(assessment, readiness))

        # Resilience context insight
        if assessment.current_challenge:
            insights.append(self._generate_resilience_context_insight(assessment, grit_scores))

        # Strength leverage insight
        strongest = grit_scores["strongest_dimension"]
        insights.append(self._generate_strength_leverage_insight(assessment, strongest, grit_scores))

        return insights

    def _generate_overall_grit_insight(self, assessment: GRITAssessment, scores: Dict) -> AssessmentInsight:
        """Generate overall GRIT level insight"""
        grit_info = scores["grit_level"]
        level = grit_info["level"]
        score = grit_info["score"]

        recommendations = self._get_level_recommendations(level)

        return AssessmentInsight(
            assessment_id=assessment.id,
            insight_type="overall_grit",
            title=f"GRIT Level: {level.title()}",
            description=f"Your overall GRIT score is {score}/7, indicating {grit_info['descriptor']}. "
                       f"Focus area: {grit_info['focus_area']}",
            confidence_score=0.9,
            actionable_recommendations=recommendations
        )

    def _generate_growth_edge_insight(self, assessment: GRITAssessment, growth_edge: GRITDimension, scores: Dict) -> AssessmentInsight:
        """Generate insight about primary growth edge"""
        dimension_score = scores["dimension_scores"][growth_edge]
        level = self._get_dimension_level(dimension_score)

        strategies = self.coaching_strategies[growth_edge][level]

        return AssessmentInsight(
            assessment_id=assessment.id,
            insight_type="growth_edge_development",
            title=f"Growth Edge: {growth_edge.value.title()}",
            description=f"Your {growth_edge.value} score ({dimension_score}/7) represents your primary "
                       f"growth opportunity for developing GRIT.",
            confidence_score=0.9,
            actionable_recommendations=strategies
        )

    def _generate_challenge_readiness_insight(self, assessment: GRITAssessment, readiness: Dict) -> AssessmentInsight:
        """Generate challenge readiness insight"""
        readiness_score = readiness["overall_readiness"]
        recommendation = readiness["recommendation"]

        action_recommendations = []
        if readiness_score >= 5.0:
            action_recommendations = [
                "Consider taking on a meaningful stretch goal",
                "Use your GRIT to support others in their challenges",
                "Document your strategies for future reference",
            ]
        elif readiness_score >= 3.5:
            action_recommendations = [
                "Complete current challenges before adding new ones",
                "Strengthen your support systems",
                "Develop additional coping strategies",
            ]
        else:
            action_recommendations = [
                "Focus on building basic resilience skills",
                "Seek mentorship or coaching support",
                "Start with smaller, manageable challenges",
            ]

        return AssessmentInsight(
            assessment_id=assessment.id,
            insight_type="challenge_readiness",
            title="Challenge Readiness Assessment",
            description=f"Your readiness for new challenges: {readiness_score}/7. {recommendation}",
            confidence_score=0.8,
            actionable_recommendations=action_recommendations
        )

    def _generate_resilience_context_insight(self, assessment: GRITAssessment, scores: Dict) -> AssessmentInsight:
        """Generate insight about current challenge context"""
        resilience_info = scores["resilience_analysis"]
        current_challenge = assessment.current_challenge

        recommendations = []
        if resilience_info["context_multiplier"] > 1.0:
            recommendations = [
                "Leverage your experience with similar challenges",
                "Continue utilizing your strong support systems",
                "Document strategies that are working well",
            ]
        else:
            recommendations = [
                "Seek additional support for this challenge",
                "Develop new coping strategies specific to this situation",
                "Consider breaking the challenge into smaller steps",
            ]

        return AssessmentInsight(
            assessment_id=assessment.id,
            insight_type="resilience_context",
            title="Current Challenge Resilience",
            description=f"Your resilience for '{current_challenge}' is enhanced by context factors "
                       f"(multiplier: {resilience_info['context_multiplier']})",
            confidence_score=0.8,
            actionable_recommendations=recommendations
        )

    def _generate_strength_leverage_insight(self, assessment: GRITAssessment, strongest: GRITDimension, scores: Dict) -> AssessmentInsight:
        """Generate insight about leveraging strengths"""
        strength_score = scores["dimension_scores"][strongest]
        level = self._get_dimension_level(strength_score)

        leverage_strategies = self.coaching_strategies[strongest][level]

        return AssessmentInsight(
            assessment_id=assessment.id,
            insight_type="strength_leverage",
            title=f"Leverage Your {strongest.value.title()} Strength",
            description=f"Your {strongest.value} (score: {strength_score}/7) is a key strength that can "
                       f"support development in other GRIT dimensions.",
            confidence_score=0.8,
            actionable_recommendations=leverage_strategies
        )

    def _get_dimension_level(self, score: int) -> str:
        """Determine coaching level for a dimension score"""
        if score <= 3:
            return "low"
        elif score <= 5:
            return "moderate"
        else:
            return "high"

    def _get_level_recommendations(self, level: str) -> List[str]:
        """Get general recommendations based on GRIT level"""
        recommendations = {
            "low": [
                "Focus on building consistency in daily habits",
                "Set small, achievable goals to build confidence",
                "Find activities that naturally engage your interest",
                "Develop basic stress management skills",
            ],
            "moderate": [
                "Clarify your long-term goals and values",
                "Develop systematic approaches to overcome obstacles",
                "Build stronger support networks",
                "Practice reframing setbacks as learning opportunities",
            ],
            "high": [
                "Take on challenging projects aligned with your passions",
                "Mentor others in developing resilience",
                "Expand your impact while maintaining balance",
                "Document and share your GRIT strategies",
            ],
            "exceptional": [
                "Lead transformational initiatives",
                "Serve as a GRIT coach or mentor for others",
                "Contribute to research on resilience and persistence",
                "Maintain sustainable practices to avoid burnout",
            ],
        }

        return recommendations.get(level, ["Continue developing all GRIT dimensions"])

    def analyze_grit_patterns(self, assessments: List[GRITAssessment]) -> List[DevelopmentPattern]:
        """Analyze GRIT development patterns across multiple assessments"""
        if len(assessments) < 2:
            return []

        patterns = []

        # Calculate GRIT scores for all assessments
        grit_data = [(a, self.calculate_grit_scores(a)) for a in assessments]

        # Overall GRIT trajectory
        patterns.extend(self._analyze_grit_trajectory(grit_data))

        # Resilience building patterns
        patterns.extend(self._analyze_resilience_building(grit_data))

        # Challenge engagement patterns
        patterns.extend(self._analyze_challenge_engagement(grit_data))

        return patterns

    def _analyze_grit_trajectory(self, grit_data: List[Tuple]) -> List[DevelopmentPattern]:
        """Analyze overall GRIT development trajectory"""
        patterns = []

        if len(grit_data) < 3:
            return patterns

        # Track overall GRIT score progression
        grit_scores = [data[1]["overall_grit_score"] for data in grit_data]
        trend = self._calculate_trend(grit_scores)

        if abs(trend) > 0.1:  # Significant GRIT trend
            patterns.append(DevelopmentPattern(
                user_id=grit_data[0][0].user_id,
                pattern_type="grit_trajectory",
                description=f"Overall GRIT has been {'improving' if trend > 0 else 'declining'} "
                           f"with a trend of {trend:.2f} per assessment",
                supporting_assessments=[data[0].id for data in grit_data],
                trend_direction="improving" if trend > 0 else "declining",
                confidence_score=min(0.9, abs(trend) * 5),
                recommendations=self._get_trajectory_recommendations(trend)
            ))

        return patterns

    def _analyze_resilience_building(self, grit_data: List[Tuple]) -> List[DevelopmentPattern]:
        """Analyze patterns in resilience building"""
        patterns = []

        # Track resilience scores and context
        resilience_data = [
            (data[0], data[1]["resilience_analysis"]["adjusted_resilience"])
            for data in grit_data
        ]

        # Look for resilience improvement pattern
        resilience_scores = [score for _, score in resilience_data]
        resilience_trend = self._calculate_trend(resilience_scores)

        if resilience_trend > 0.1:
            patterns.append(DevelopmentPattern(
                user_id=grit_data[0][0].user_id,
                pattern_type="resilience_building",
                description=f"Resilience capacity has been steadily improving (trend: {resilience_trend:.2f})",
                supporting_assessments=[data[0].id for data in grit_data],
                trend_direction="improving",
                confidence_score=min(0.8, resilience_trend * 3),
                recommendations=[
                    "Continue building on your resilience strategies",
                    "Consider taking on gradually more challenging situations",
                    "Share your resilience journey with others who might benefit",
                ]
            ))

        return patterns

    def _analyze_challenge_engagement(self, grit_data: List[Tuple]) -> List[DevelopmentPattern]:
        """Analyze patterns in how user engages with challenges"""
        patterns = []

        # Look at challenge frequency and types
        challenges = [data[0].current_challenge for data in grit_data if data[0].current_challenge]

        if len(challenges) >= len(grit_data) * 0.7:  # User frequently has active challenges
            patterns.append(DevelopmentPattern(
                user_id=grit_data[0][0].user_id,
                pattern_type="high_challenge_engagement",
                description="You consistently engage with meaningful challenges, showing strong commitment to growth",
                supporting_assessments=[data[0].id for data in grit_data],
                trend_direction="stable",
                confidence_score=0.8,
                recommendations=[
                    "Monitor for burnout while maintaining high engagement",
                    "Ensure you have adequate recovery time between major challenges",
                    "Consider mentoring others who struggle with commitment",
                ]
            ))

        return patterns

    def _calculate_trend(self, scores: List[float]) -> float:
        """Calculate trend direction and magnitude using linear regression"""
        if len(scores) < 2:
            return 0.0

        x = list(range(len(scores)))
        n = len(scores)
        sum_x = sum(x)
        sum_y = sum(scores)
        sum_xy = sum(x[i] * scores[i] for i in range(n))
        sum_x2 = sum(x[i] ** 2 for i in range(n))

        if n * sum_x2 - sum_x ** 2 == 0:
            return 0.0

        slope = (n * sum_xy - sum_x * sum_y) / (n * sum_x2 - sum_x ** 2)
        return slope

    def _get_trajectory_recommendations(self, trend: float) -> List[str]:
        """Get recommendations based on GRIT trajectory"""
        if trend > 0:
            return [
                "Continue your current GRIT development practices",
                "Consider setting more ambitious long-term goals",
                "Share your growth strategies with others",
                "Document what's working for future reference",
            ]
        else:
            return [
                "Reassess what may be impacting your GRIT development",
                "Return to foundational practices that previously worked",
                "Consider getting support from a coach or mentor",
                "Focus on one GRIT dimension at a time for clearer progress",
            ]