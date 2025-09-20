"""
Flow State Assessment Engine

Implements the Flow Science assessment framework based on Mihaly Csikszentmihalyi's research
and Steven Kotler's Flow Genome Project work.
"""

import statistics
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from uuid import UUID

from app.models.assessment import (
    FlowDailyAssessment,
    FlowTrigger,
    FlowBlocker,
    AssessmentInsight,
    DevelopmentPattern,
)


class FlowAssessmentEngine:
    """Flow state assessment and analysis engine"""

    # Flow state thresholds based on research
    FLOW_STATE_THRESHOLD = 3.5  # Average score across dimensions for flow state
    OPTIMAL_CHALLENGE_RANGE = (3, 5)  # Sweet spot for struggle dimension
    FLOW_CONSISTENCY_THRESHOLD = 0.8  # For pattern recognition

    def __init__(self):
        self.trigger_weights = self._initialize_trigger_weights()
        self.blocker_penalties = self._initialize_blocker_penalties()

    def _initialize_trigger_weights(self) -> Dict[FlowTrigger, float]:
        """Initialize flow trigger importance weights based on research"""
        return {
            # Psychological triggers (highest impact)
            FlowTrigger.CLEAR_GOALS: 1.0,
            FlowTrigger.IMMEDIATE_FEEDBACK: 1.0,
            FlowTrigger.CHALLENGE_SKILLS_BALANCE: 1.0,
            FlowTrigger.DEEP_CONCENTRATION: 0.9,
            FlowTrigger.PRESENT_MOMENT: 0.9,
            FlowTrigger.INTRINSIC_MOTIVATION: 0.8,
            FlowTrigger.SENSE_OF_CONTROL: 0.8,

            # Environmental triggers (medium impact)
            FlowTrigger.RICH_ENVIRONMENT: 0.7,
            FlowTrigger.UNPREDICTABILITY: 0.6,
            FlowTrigger.COMPLEXITY: 0.6,
            FlowTrigger.NOVELTY: 0.5,
            FlowTrigger.HIGH_CONSEQUENCES: 0.7,

            # Creative triggers (medium-high impact)
            FlowTrigger.CREATIVITY: 0.8,
            FlowTrigger.PATTERN_RECOGNITION: 0.7,
            FlowTrigger.LATERAL_THINKING: 0.6,

            # Social triggers (variable impact)
            FlowTrigger.SHARED_GOALS: 0.6,
            FlowTrigger.EQUAL_PARTICIPATION: 0.5,

            # Meta triggers (high impact)
            FlowTrigger.ACTION_AWARENESS: 0.9,
            FlowTrigger.SELF_CONSCIOUSNESS: -0.3,  # Negative trigger
            FlowTrigger.TRANSFORMATION: 0.8,
            FlowTrigger.PEAK_PERFORMANCE: 0.9,
            FlowTrigger.ALTERED_TIME: 0.7,
        }

    def _initialize_blocker_penalties(self) -> Dict[FlowBlocker, float]:
        """Initialize flow blocker penalty weights"""
        return {
            FlowBlocker.MULTITASKING: -0.8,
            FlowBlocker.INTERRUPTIONS: -0.7,
            FlowBlocker.UNCLEAR_GOALS: -0.9,
            FlowBlocker.LACK_FEEDBACK: -0.8,
            FlowBlocker.SKILL_CHALLENGE_MISMATCH: -1.0,
            FlowBlocker.EXTERNAL_DISTRACTIONS: -0.6,
            FlowBlocker.NEGATIVE_SELF_TALK: -0.7,
            FlowBlocker.FEAR_FAILURE: -0.8,
            FlowBlocker.PERFECTIONISM: -0.6,
            FlowBlocker.PHYSICAL_DISCOMFORT: -0.5,
        }

    def calculate_flow_score(self, assessment: FlowDailyAssessment) -> Dict[str, float]:
        """Calculate comprehensive flow scores from assessment"""

        # Base score from 4 dimensions
        dimension_scores = [
            assessment.struggle_score,
            assessment.release_score,
            assessment.flow_score,
            assessment.recovery_score,
        ]
        base_score = statistics.mean(dimension_scores)

        # Trigger enhancement
        trigger_boost = self._calculate_trigger_boost(assessment.triggers_present)

        # Blocker penalty
        blocker_penalty = self._calculate_blocker_penalty(assessment.blockers_present)

        # Overall flow score (clamped to 1-5 range)
        overall_score = max(1.0, min(5.0, base_score + trigger_boost + blocker_penalty))

        # Flow state determination
        flow_state_achieved = overall_score >= self.FLOW_STATE_THRESHOLD

        # Challenge-skills balance assessment
        challenge_skills_balance = self._assess_challenge_skills_balance(assessment)

        return {
            "base_score": round(base_score, 2),
            "trigger_boost": round(trigger_boost, 2),
            "blocker_penalty": round(blocker_penalty, 2),
            "overall_score": round(overall_score, 2),
            "flow_state_achieved": flow_state_achieved,
            "challenge_skills_balance": challenge_skills_balance,
            "dimension_harmony": self._calculate_dimension_harmony(dimension_scores),
        }

    def _calculate_trigger_boost(self, triggers: List[FlowTrigger]) -> float:
        """Calculate flow enhancement from present triggers"""
        if not triggers:
            return 0.0

        trigger_values = [self.trigger_weights.get(trigger, 0.0) for trigger in triggers]
        # Use diminishing returns for multiple triggers
        boost = sum(trigger_values) * 0.3  # Scale factor to prevent over-boosting
        return min(boost, 1.5)  # Cap the boost

    def _calculate_blocker_penalty(self, blockers: List[FlowBlocker]) -> float:
        """Calculate flow reduction from present blockers"""
        if not blockers:
            return 0.0

        penalty_values = [self.blocker_penalties.get(blocker, 0.0) for blocker in blockers]
        # Blockers have compounding negative effects
        penalty = sum(penalty_values) * 0.4  # Scale factor
        return max(penalty, -2.0)  # Cap the penalty

    def _assess_challenge_skills_balance(self, assessment: FlowDailyAssessment) -> str:
        """Assess challenge-skills balance from struggle score"""
        struggle = assessment.struggle_score

        if struggle < 2:
            return "underchallenged"  # Boredom zone
        elif struggle > 4:
            return "overchallenged"   # Anxiety zone
        else:
            return "balanced"         # Flow zone

    def _calculate_dimension_harmony(self, scores: List[int]) -> float:
        """Calculate how harmonious the four dimensions are (lower variance = better harmony)"""
        if len(scores) < 2:
            return 1.0

        variance = statistics.variance(scores)
        # Convert variance to harmony score (0-1, higher is better)
        harmony = max(0.0, 1.0 - (variance / 4.0))  # Normalize by max possible variance
        return round(harmony, 3)

    def generate_insights(self, assessment: FlowDailyAssessment, flow_scores: Dict[str, float]) -> List[AssessmentInsight]:
        """Generate actionable insights from flow assessment"""
        insights = []

        # Flow state insight
        if flow_scores["flow_state_achieved"]:
            insights.append(AssessmentInsight(
                assessment_id=assessment.id,
                insight_type="flow_achievement",
                title="Flow State Achieved",
                description=f"You achieved a flow state with an overall score of {flow_scores['overall_score']}/5. "
                           f"This indicates optimal performance conditions.",
                confidence_score=0.9,
                actionable_recommendations=[
                    "Note the conditions that led to this flow state",
                    "Try to replicate these conditions in similar activities",
                    "Consider extending this activity or similar ones",
                ]
            ))
        else:
            insights.append(AssessmentInsight(
                assessment_id=assessment.id,
                insight_type="flow_optimization",
                title="Flow State Opportunity",
                description=f"Flow score of {flow_scores['overall_score']}/5 suggests room for optimization.",
                confidence_score=0.8,
                actionable_recommendations=self._get_optimization_recommendations(assessment, flow_scores)
            ))

        # Challenge-skills balance insight
        balance = flow_scores["challenge_skills_balance"]
        if balance != "balanced":
            insights.append(self._generate_balance_insight(assessment, balance))

        # Blocker insight
        if assessment.blockers_present:
            insights.append(self._generate_blocker_insight(assessment))

        # Trigger insight
        if assessment.triggers_present:
            insights.append(self._generate_trigger_insight(assessment))

        return insights

    def _get_optimization_recommendations(self, assessment: FlowDailyAssessment, flow_scores: Dict[str, float]) -> List[str]:
        """Generate specific optimization recommendations"""
        recommendations = []

        # Address low dimensions
        if assessment.struggle_score < 3:
            recommendations.append("Increase challenge level to engage more deeply")
        if assessment.release_score < 3:
            recommendations.append("Practice letting go of control and trusting the process")
        if assessment.flow_score < 3:
            recommendations.append("Eliminate distractions and focus on single-tasking")
        if assessment.recovery_score < 3:
            recommendations.append("Ensure adequate rest and integration time")

        # Address blockers
        if assessment.blockers_present:
            recommendations.append("Address identified flow blockers before next session")

        # Enhance triggers
        if len(assessment.triggers_present) < 3:
            recommendations.append("Incorporate more flow triggers into your environment")

        return recommendations

    def _generate_balance_insight(self, assessment: FlowDailyAssessment, balance: str) -> AssessmentInsight:
        """Generate challenge-skills balance insight"""
        if balance == "underchallenged":
            return AssessmentInsight(
                assessment_id=assessment.id,
                insight_type="challenge_balance",
                title="Increase Challenge Level",
                description="Your struggle score suggests you may be underchallenged, which can lead to boredom.",
                confidence_score=0.8,
                actionable_recommendations=[
                    "Set more ambitious goals for this activity",
                    "Add complexity or new constraints",
                    "Seek feedback to identify areas for improvement",
                ]
            )
        else:  # overchallenged
            return AssessmentInsight(
                assessment_id=assessment.id,
                insight_type="challenge_balance",
                title="Reduce Challenge Pressure",
                description="Your struggle score suggests you may be overchallenged, which can create anxiety.",
                confidence_score=0.8,
                actionable_recommendations=[
                    "Break down the challenge into smaller steps",
                    "Focus on building relevant skills first",
                    "Seek support or guidance to reduce overwhelm",
                ]
            )

    def _generate_blocker_insight(self, assessment: FlowDailyAssessment) -> AssessmentInsight:
        """Generate insight about present flow blockers"""
        top_blockers = assessment.blockers_present[:3]  # Focus on top 3

        recommendations = []
        for blocker in top_blockers:
            if blocker == FlowBlocker.MULTITASKING:
                recommendations.append("Practice single-tasking and batch similar activities")
            elif blocker == FlowBlocker.INTERRUPTIONS:
                recommendations.append("Create boundaries and communication protocols")
            elif blocker == FlowBlocker.UNCLEAR_GOALS:
                recommendations.append("Define specific, measurable objectives before starting")
            # Add more specific recommendations as needed

        return AssessmentInsight(
            assessment_id=assessment.id,
            insight_type="blocker_management",
            title="Address Flow Blockers",
            description=f"Identified {len(assessment.blockers_present)} flow blockers that may be limiting your performance.",
            confidence_score=0.9,
            actionable_recommendations=recommendations or ["Review and address the identified flow blockers"]
        )

    def _generate_trigger_insight(self, assessment: FlowDailyAssessment) -> AssessmentInsight:
        """Generate insight about present flow triggers"""
        strong_triggers = [t for t in assessment.triggers_present if self.trigger_weights.get(t, 0) > 0.7]

        return AssessmentInsight(
            assessment_id=assessment.id,
            insight_type="trigger_amplification",
            title="Leverage Flow Triggers",
            description=f"You activated {len(assessment.triggers_present)} flow triggers, "
                       f"including {len(strong_triggers)} high-impact ones.",
            confidence_score=0.8,
            actionable_recommendations=[
                "Continue leveraging these effective triggers",
                "Experiment with additional environmental triggers",
                "Document trigger combinations that work best for you",
            ]
        )

    def analyze_flow_patterns(self, assessments: List[FlowDailyAssessment], days: int = 7) -> List[DevelopmentPattern]:
        """Analyze flow patterns across multiple assessments"""
        if len(assessments) < 3:
            return []

        patterns = []

        # Calculate flow scores for all assessments
        flow_data = [(a, self.calculate_flow_score(a)) for a in assessments]

        # Time-based patterns
        patterns.extend(self._analyze_temporal_patterns(flow_data, days))

        # Trigger/blocker patterns
        patterns.extend(self._analyze_trigger_blocker_patterns(flow_data))

        # Performance patterns
        patterns.extend(self._analyze_performance_patterns(flow_data))

        return patterns

    def _analyze_temporal_patterns(self, flow_data: List[Tuple], days: int) -> List[DevelopmentPattern]:
        """Analyze time-based flow patterns"""
        patterns = []

        if len(flow_data) < days:
            return patterns

        # Get recent flow scores
        recent_scores = [data[1]["overall_score"] for data in flow_data[-days:]]

        # Trend analysis
        if len(recent_scores) >= 3:
            trend = self._calculate_trend(recent_scores)
            if abs(trend) > 0.1:  # Significant trend
                patterns.append(DevelopmentPattern(
                    user_id=flow_data[0][0].user_id,
                    pattern_type="flow_trend",
                    description=f"Flow scores have been {'increasing' if trend > 0 else 'decreasing'} "
                               f"over the past {days} days (trend: {trend:.2f})",
                    supporting_assessments=[data[0].id for data in flow_data[-days:]],
                    trend_direction="improving" if trend > 0 else "declining",
                    confidence_score=min(0.9, abs(trend) * 2),
                    recommendations=self._get_trend_recommendations(trend)
                ))

        return patterns

    def _analyze_trigger_blocker_patterns(self, flow_data: List[Tuple]) -> List[DevelopmentPattern]:
        """Analyze patterns in trigger and blocker usage"""
        patterns = []

        # Analyze most effective triggers
        trigger_effectiveness = {}
        for assessment, scores in flow_data:
            for trigger in assessment.triggers_present:
                if trigger not in trigger_effectiveness:
                    trigger_effectiveness[trigger] = []
                trigger_effectiveness[trigger].append(scores["overall_score"])

        # Find consistently effective triggers
        effective_triggers = []
        for trigger, scores in trigger_effectiveness.items():
            if len(scores) >= 3 and statistics.mean(scores) > 3.5:
                effective_triggers.append((trigger, statistics.mean(scores)))

        if effective_triggers:
            effective_triggers.sort(key=lambda x: x[1], reverse=True)
            patterns.append(DevelopmentPattern(
                user_id=flow_data[0][0].user_id,
                pattern_type="effective_triggers",
                description=f"Identified {len(effective_triggers)} consistently effective flow triggers",
                supporting_assessments=[data[0].id for data in flow_data],
                trend_direction="stable",
                confidence_score=0.8,
                recommendations=[
                    f"Continue using {effective_triggers[0][0].value} (avg score: {effective_triggers[0][1]:.1f})",
                    "Systematically incorporate these proven triggers",
                    "Experiment with combining your top triggers",
                ]
            ))

        return patterns

    def _analyze_performance_patterns(self, flow_data: List[Tuple]) -> List[DevelopmentPattern]:
        """Analyze performance-related patterns"""
        patterns = []

        # Consistency analysis
        flow_scores = [data[1]["overall_score"] for data in flow_data]
        consistency = 1.0 - (statistics.stdev(flow_scores) / 4.0)  # Normalize by max range

        if consistency > self.FLOW_CONSISTENCY_THRESHOLD:
            patterns.append(DevelopmentPattern(
                user_id=flow_data[0][0].user_id,
                pattern_type="flow_consistency",
                description=f"High flow consistency detected (score: {consistency:.2f})",
                supporting_assessments=[data[0].id for data in flow_data],
                trend_direction="stable",
                confidence_score=consistency,
                recommendations=[
                    "Your flow practice is becoming consistent",
                    "Consider gradually increasing challenge levels",
                    "Explore new domains to apply your flow skills",
                ]
            ))

        return patterns

    def _calculate_trend(self, scores: List[float]) -> float:
        """Calculate trend direction and magnitude"""
        if len(scores) < 2:
            return 0.0

        # Simple linear trend calculation
        x = list(range(len(scores)))
        n = len(scores)
        sum_x = sum(x)
        sum_y = sum(scores)
        sum_xy = sum(x[i] * scores[i] for i in range(n))
        sum_x2 = sum(x[i] ** 2 for i in range(n))

        # Slope of best fit line
        slope = (n * sum_xy - sum_x * sum_y) / (n * sum_x2 - sum_x ** 2)
        return slope

    def _get_trend_recommendations(self, trend: float) -> List[str]:
        """Get recommendations based on trend direction"""
        if trend > 0:
            return [
                "Continue current practices that are working",
                "Gradually increase challenge levels",
                "Document successful strategies for future reference",
            ]
        else:
            return [
                "Review recent changes that may be affecting flow",
                "Return to previously successful flow conditions",
                "Consider if external factors are impacting performance",
                "Focus on addressing identified blockers",
            ]