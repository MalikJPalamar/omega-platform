"""
Integral Theory Assessment Engine

Implements assessment framework based on Ken Wilber's Integral Theory,
focusing on the 5-dimension wholeness model: Wake Up, Grow Up, Clean Up, Open Up, Show Up.
"""

import statistics
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from uuid import UUID

from app.models.assessment import (
    IntegralRadarAssessment,
    IntegralDimension,
    AssessmentInsight,
    DevelopmentPattern,
)


class IntegralAssessmentEngine:
    """Integral theory assessment and development analysis engine"""

    # Development stage thresholds (1-10 scale)
    DEVELOPMENT_STAGES = {
        "emerging": (1, 3),
        "developing": (4, 6),
        "established": (7, 8),
        "mastering": (9, 10),
    }

    # Balance thresholds for holistic development
    BALANCE_THRESHOLD = 2.0  # Max acceptable difference between dimensions
    INTEGRATION_THRESHOLD = 7.0  # Minimum score for integrated development

    def __init__(self):
        self.dimension_weights = self._initialize_dimension_weights()
        self.development_descriptors = self._initialize_development_descriptors()

    def _initialize_dimension_weights(self) -> Dict[IntegralDimension, float]:
        """Initialize dimension importance weights for overall development"""
        return {
            IntegralDimension.WAKE_UP: 1.0,    # Consciousness - foundation
            IntegralDimension.GROW_UP: 0.9,    # Cognitive development - critical
            IntegralDimension.CLEAN_UP: 0.8,   # Shadow work - essential
            IntegralDimension.OPEN_UP: 0.8,    # Heart opening - essential
            IntegralDimension.SHOW_UP: 0.7,    # Service - important but builds on others
        }

    def _initialize_development_descriptors(self) -> Dict[str, Dict[IntegralDimension, str]]:
        """Initialize development stage descriptors for each dimension"""
        return {
            "emerging": {
                IntegralDimension.WAKE_UP: "Beginning awareness of consciousness states",
                IntegralDimension.GROW_UP: "Concrete operational thinking, early perspective-taking",
                IntegralDimension.CLEAN_UP: "Initial recognition of emotional patterns",
                IntegralDimension.OPEN_UP: "Basic emotional awareness and expression",
                IntegralDimension.SHOW_UP: "Self-focused service, helping immediate circle",
            },
            "developing": {
                IntegralDimension.WAKE_UP: "Regular contemplative practice, some state experiences",
                IntegralDimension.GROW_UP: "Formal operational thinking, multiple perspectives",
                IntegralDimension.CLEAN_UP: "Active shadow work, therapy, emotional processing",
                IntegralDimension.OPEN_UP: "Compassionate relationships, empathy development",
                IntegralDimension.SHOW_UP: "Community service, mission-driven work",
            },
            "established": {
                IntegralDimension.WAKE_UP: "Stable witness consciousness, integrated practice",
                IntegralDimension.GROW_UP: "Post-formal thinking, integral perspectives",
                IntegralDimension.CLEAN_UP: "Integrated shadow material, emotional maturity",
                IntegralDimension.OPEN_UP: "Unconditional love capacity, heart wisdom",
                IntegralDimension.SHOW_UP: "Global service orientation, systemic impact",
            },
            "mastering": {
                IntegralDimension.WAKE_UP: "Non-dual awareness, enlightened perspective",
                IntegralDimension.GROW_UP: "Meta-systematic thinking, world-centric wisdom",
                IntegralDimension.CLEAN_UP: "Complete psychological integration",
                IntegralDimension.OPEN_UP: "Bodhisattva-level compassion and wisdom",
                IntegralDimension.SHOW_UP: "Dharmic service, evolutionary contribution",
            }
        }

    def calculate_integral_scores(self, assessment: IntegralRadarAssessment) -> Dict[str, any]:
        """Calculate comprehensive integral development scores"""

        # Individual dimension scores
        dimension_scores = {
            IntegralDimension.WAKE_UP: assessment.wake_up_score,
            IntegralDimension.GROW_UP: assessment.grow_up_score,
            IntegralDimension.CLEAN_UP: assessment.clean_up_score,
            IntegralDimension.OPEN_UP: assessment.open_up_score,
            IntegralDimension.SHOW_UP: assessment.show_up_score,
        }

        # Weighted overall development score
        weighted_scores = [
            score * self.dimension_weights[dim]
            for dim, score in dimension_scores.items()
        ]
        overall_score = sum(weighted_scores) / sum(self.dimension_weights.values())

        # Development stage analysis
        stage_analysis = self._analyze_development_stages(dimension_scores)

        # Balance and integration analysis
        balance_analysis = self._analyze_balance(dimension_scores)

        # Identify strengths and growth edges
        strengths_growth = self._identify_strengths_and_growth_edges(dimension_scores)

        return {
            "dimension_scores": dimension_scores,
            "overall_score": round(overall_score, 2),
            "development_stage": stage_analysis,
            "balance_analysis": balance_analysis,
            "strengths": strengths_growth["strengths"],
            "growth_edges": strengths_growth["growth_edges"],
            "integration_level": self._calculate_integration_level(dimension_scores),
            "holistic_development": self._assess_holistic_development(dimension_scores),
        }

    def _analyze_development_stages(self, scores: Dict[IntegralDimension, int]) -> Dict[str, any]:
        """Analyze development stage for each dimension and overall"""
        dimension_stages = {}

        for dimension, score in scores.items():
            for stage, (min_score, max_score) in self.DEVELOPMENT_STAGES.items():
                if min_score <= score <= max_score:
                    dimension_stages[dimension] = {
                        "stage": stage,
                        "score": score,
                        "descriptor": self.development_descriptors[stage][dimension]
                    }
                    break

        # Overall development stage (based on lowest dimension to ensure integration)
        min_score = min(scores.values())
        overall_stage = "emerging"
        for stage, (min_threshold, max_threshold) in self.DEVELOPMENT_STAGES.items():
            if min_threshold <= min_score <= max_threshold:
                overall_stage = stage
                break

        return {
            "overall_stage": overall_stage,
            "dimension_stages": dimension_stages,
            "stage_distribution": self._calculate_stage_distribution(dimension_stages),
        }

    def _analyze_balance(self, scores: Dict[IntegralDimension, int]) -> Dict[str, any]:
        """Analyze balance and harmony across dimensions"""
        score_values = list(scores.values())

        # Statistical measures
        mean_score = statistics.mean(score_values)
        std_dev = statistics.stdev(score_values) if len(score_values) > 1 else 0
        score_range = max(score_values) - min(score_values)

        # Balance assessment
        is_balanced = score_range <= self.BALANCE_THRESHOLD
        balance_score = max(0, 1 - (score_range / 9))  # Normalize to 0-1

        # Identify imbalances
        imbalances = []
        if score_range > self.BALANCE_THRESHOLD:
            highest_dim = max(scores, key=scores.get)
            lowest_dim = min(scores, key=scores.get)
            imbalances.append({
                "type": "dimension_gap",
                "highest": {"dimension": highest_dim, "score": scores[highest_dim]},
                "lowest": {"dimension": lowest_dim, "score": scores[lowest_dim]},
                "gap": scores[highest_dim] - scores[lowest_dim],
            })

        return {
            "is_balanced": is_balanced,
            "balance_score": round(balance_score, 3),
            "standard_deviation": round(std_dev, 2),
            "score_range": score_range,
            "mean_score": round(mean_score, 2),
            "imbalances": imbalances,
        }

    def _identify_strengths_and_growth_edges(self, scores: Dict[IntegralDimension, int]) -> Dict[str, List]:
        """Identify dimensional strengths and growth edges"""
        mean_score = statistics.mean(scores.values())

        strengths = []
        growth_edges = []

        for dimension, score in scores.items():
            if score >= mean_score + 1:
                strengths.append({
                    "dimension": dimension,
                    "score": score,
                    "level": "strength"
                })
            elif score <= mean_score - 1:
                growth_edges.append({
                    "dimension": dimension,
                    "score": score,
                    "level": "growth_edge"
                })

        # Sort by score
        strengths.sort(key=lambda x: x["score"], reverse=True)
        growth_edges.sort(key=lambda x: x["score"])

        return {
            "strengths": strengths,
            "growth_edges": growth_edges,
        }

    def _calculate_integration_level(self, scores: Dict[IntegralDimension, int]) -> Dict[str, any]:
        """Calculate integration level across dimensions"""
        score_values = list(scores.values())

        # Integration requires all dimensions above threshold
        all_integrated = all(score >= self.INTEGRATION_THRESHOLD for score in score_values)

        # Integration score (geometric mean for more conservative assessment)
        integration_score = (
            scores[IntegralDimension.WAKE_UP] *
            scores[IntegralDimension.GROW_UP] *
            scores[IntegralDimension.CLEAN_UP] *
            scores[IntegralDimension.OPEN_UP] *
            scores[IntegralDimension.SHOW_UP]
        ) ** (1/5)

        # Integration challenges
        integration_challenges = []
        for dimension, score in scores.items():
            if score < self.INTEGRATION_THRESHOLD:
                integration_challenges.append({
                    "dimension": dimension,
                    "score": score,
                    "gap": self.INTEGRATION_THRESHOLD - score,
                })

        return {
            "is_integrated": all_integrated,
            "integration_score": round(integration_score, 2),
            "challenges": integration_challenges,
            "integration_percentage": round((integration_score / 10) * 100, 1),
        }

    def _assess_holistic_development(self, scores: Dict[IntegralDimension, int]) -> Dict[str, any]:
        """Assess holistic development patterns"""

        # Vertical development (depth in each dimension)
        vertical_development = statistics.mean(scores.values())

        # Horizontal development (breadth across dimensions)
        min_score = min(scores.values())
        horizontal_development = min_score  # Limited by weakest dimension

        # Spiral development (integration of previous stages)
        spiral_development = self._assess_spiral_development(scores)

        return {
            "vertical_development": round(vertical_development, 2),
            "horizontal_development": horizontal_development,
            "spiral_development": spiral_development,
            "holistic_score": round((vertical_development + horizontal_development + spiral_development) / 3, 2),
        }

    def _assess_spiral_development(self, scores: Dict[IntegralDimension, int]) -> float:
        """Assess spiral/evolutionary development (each stage includes and transcends previous)"""
        # Simple heuristic: spiral development requires progressive integration
        # Check if there are no major gaps in development
        score_values = sorted(scores.values())

        # Look for smooth progression (no major jumps)
        spiral_score = 10.0
        for i in range(1, len(score_values)):
            gap = score_values[i] - score_values[i-1]
            if gap > 3:  # Major developmental gap
                spiral_score -= gap

        return max(1.0, min(10.0, spiral_score))

    def _calculate_stage_distribution(self, dimension_stages: Dict) -> Dict[str, int]:
        """Calculate distribution of dimensions across development stages"""
        distribution = {stage: 0 for stage in self.DEVELOPMENT_STAGES.keys()}

        for stage_info in dimension_stages.values():
            stage = stage_info["stage"]
            distribution[stage] += 1

        return distribution

    def generate_insights(self, assessment: IntegralRadarAssessment, integral_scores: Dict) -> List[AssessmentInsight]:
        """Generate actionable insights from integral assessment"""
        insights = []

        # Overall development insight
        insights.append(self._generate_overall_development_insight(assessment, integral_scores))

        # Balance insight
        if not integral_scores["balance_analysis"]["is_balanced"]:
            insights.append(self._generate_balance_insight(assessment, integral_scores))

        # Growth edge insights
        growth_edges = integral_scores["growth_edges"]
        if growth_edges:
            insights.append(self._generate_growth_edge_insight(assessment, growth_edges))

        # Strength insights
        strengths = integral_scores["strengths"]
        if strengths:
            insights.append(self._generate_strength_insight(assessment, strengths))

        # Integration insight
        if not integral_scores["integration_level"]["is_integrated"]:
            insights.append(self._generate_integration_insight(assessment, integral_scores))

        return insights

    def _generate_overall_development_insight(self, assessment: IntegralRadarAssessment, scores: Dict) -> AssessmentInsight:
        """Generate overall development insight"""
        stage = scores["development_stage"]["overall_stage"]
        overall_score = scores["overall_score"]

        return AssessmentInsight(
            assessment_id=assessment.id,
            insight_type="overall_development",
            title=f"Overall Development: {stage.title()}",
            description=f"Your integral development is at the {stage} stage with an overall score of {overall_score}/10. "
                       f"This represents your current level of consciousness and capacity for complexity.",
            confidence_score=0.9,
            actionable_recommendations=self._get_stage_recommendations(stage, scores)
        )

    def _generate_balance_insight(self, assessment: IntegralRadarAssessment, scores: Dict) -> AssessmentInsight:
        """Generate balance insight for dimensional harmony"""
        balance_info = scores["balance_analysis"]
        imbalances = balance_info["imbalances"]

        recommendations = []
        if imbalances:
            for imbalance in imbalances:
                lowest_dim = imbalance["lowest"]["dimension"]
                recommendations.append(f"Focus development on {lowest_dim.value} dimension")
                recommendations.append(f"Consider practices that integrate {lowest_dim.value} with your strengths")

        return AssessmentInsight(
            assessment_id=assessment.id,
            insight_type="dimensional_balance",
            title="Development Balance Opportunity",
            description=f"Your development shows some imbalance (range: {balance_info['score_range']}). "
                       f"Balanced development accelerates overall growth.",
            confidence_score=0.8,
            actionable_recommendations=recommendations
        )

    def _generate_growth_edge_insight(self, assessment: IntegralRadarAssessment, growth_edges: List) -> AssessmentInsight:
        """Generate insight about primary growth edges"""
        primary_edge = growth_edges[0]["dimension"]

        recommendations = self._get_dimension_recommendations(primary_edge, "growth")

        return AssessmentInsight(
            assessment_id=assessment.id,
            insight_type="growth_edge",
            title=f"Primary Growth Edge: {primary_edge.value.title()}",
            description=f"Your {primary_edge.value} dimension (score: {growth_edges[0]['score']}) represents "
                       f"your primary growth edge and development opportunity.",
            confidence_score=0.9,
            actionable_recommendations=recommendations
        )

    def _generate_strength_insight(self, assessment: IntegralRadarAssessment, strengths: List) -> AssessmentInsight:
        """Generate insight about dimensional strengths"""
        primary_strength = strengths[0]["dimension"]

        recommendations = self._get_dimension_recommendations(primary_strength, "strength")

        return AssessmentInsight(
            assessment_id=assessment.id,
            insight_type="strength_leverage",
            title=f"Key Strength: {primary_strength.value.title()}",
            description=f"Your {primary_strength.value} dimension (score: {strengths[0]['score']}) is a key strength "
                       f"that can support development in other areas.",
            confidence_score=0.8,
            actionable_recommendations=recommendations
        )

    def _generate_integration_insight(self, assessment: IntegralRadarAssessment, scores: Dict) -> AssessmentInsight:
        """Generate insight about integration opportunities"""
        integration_info = scores["integration_level"]
        challenges = integration_info["challenges"]

        recommendations = []
        for challenge in challenges:
            dim = challenge["dimension"]
            recommendations.append(f"Prioritize {dim.value} development to reach integration threshold")

        recommendations.extend([
            "Practice exercises that connect multiple dimensions",
            "Seek mentorship in your challenging areas",
            "Consider integral practices that develop all dimensions simultaneously",
        ])

        return AssessmentInsight(
            assessment_id=assessment.id,
            insight_type="integration_development",
            title="Integration Development Opportunity",
            description=f"Integration level: {integration_info['integration_percentage']}%. "
                       f"Focus on bringing weaker dimensions up to integration threshold.",
            confidence_score=0.8,
            actionable_recommendations=recommendations
        )

    def _get_stage_recommendations(self, stage: str, scores: Dict) -> List[str]:
        """Get recommendations based on overall development stage"""
        recommendations = {
            "emerging": [
                "Establish regular contemplative practice (meditation, journaling)",
                "Engage in perspective-taking exercises and diverse viewpoints",
                "Begin basic emotional awareness and regulation practices",
            ],
            "developing": [
                "Deepen contemplative practice with formal training",
                "Engage in shadow work or therapy for emotional integration",
                "Expand service activities beyond immediate circle",
            ],
            "established": [
                "Mentor others in integral development",
                "Take on leadership roles that serve larger systems",
                "Integrate advanced contemplative and developmental practices",
            ],
            "mastering": [
                "Serve as wisdom teacher or guide for others",
                "Contribute to evolutionary and cultural transformation",
                "Embody integral principles in all life domains",
            ],
        }

        return recommendations.get(stage, ["Continue balanced development across all dimensions"])

    def _get_dimension_recommendations(self, dimension: IntegralDimension, context: str) -> List[str]:
        """Get specific recommendations for a dimension"""
        recommendations = {
            IntegralDimension.WAKE_UP: {
                "growth": [
                    "Establish daily meditation or contemplative practice",
                    "Study consciousness and contemplative traditions",
                    "Attend retreats or consciousness workshops",
                ],
                "strength": [
                    "Use your awareness to support others' awakening",
                    "Integrate insights from different consciousness states",
                    "Teach or share contemplative practices",
                ]
            },
            IntegralDimension.GROW_UP: {
                "growth": [
                    "Study developmental psychology and integral theory",
                    "Practice perspective-taking from multiple viewpoints",
                    "Engage with complex, systemic challenges",
                ],
                "strength": [
                    "Apply your cognitive complexity to help others",
                    "Take on leadership roles requiring systems thinking",
                    "Mentor others in developmental understanding",
                ]
            },
            IntegralDimension.CLEAN_UP: {
                "growth": [
                    "Engage in therapy or shadow work practices",
                    "Practice emotional regulation and processing",
                    "Work with triggers and reactive patterns",
                ],
                "strength": [
                    "Support others in their emotional healing journey",
                    "Model emotional maturity and authenticity",
                    "Facilitate healing spaces or practices",
                ]
            },
            IntegralDimension.OPEN_UP: {
                "growth": [
                    "Practice loving-kindness and compassion meditation",
                    "Engage in relationship skills and communication training",
                    "Cultivate empathy through diverse relationship experiences",
                ],
                "strength": [
                    "Use your heart wisdom to guide and heal others",
                    "Create compassionate communities and spaces",
                    "Teach or model heart-centered practices",
                ]
            },
            IntegralDimension.SHOW_UP: {
                "growth": [
                    "Identify your unique gifts and calling",
                    "Engage in service activities aligned with your values",
                    "Develop skills needed for your contribution",
                ],
                "strength": [
                    "Expand the scope and impact of your service",
                    "Inspire others to find and express their gifts",
                    "Lead initiatives that serve collective well-being",
                ]
            },
        }

        return recommendations.get(dimension, {}).get(context, ["Continue developing this dimension"])

    def analyze_integral_patterns(self, assessments: List[IntegralRadarAssessment]) -> List[DevelopmentPattern]:
        """Analyze integral development patterns across multiple assessments"""
        if len(assessments) < 2:
            return []

        patterns = []

        # Calculate integral scores for all assessments
        integral_data = [(a, self.calculate_integral_scores(a)) for a in assessments]

        # Development trajectory patterns
        patterns.extend(self._analyze_development_trajectory(integral_data))

        # Balance evolution patterns
        patterns.extend(self._analyze_balance_evolution(integral_data))

        # Integration progress patterns
        patterns.extend(self._analyze_integration_progress(integral_data))

        return patterns

    def _analyze_development_trajectory(self, integral_data: List[Tuple]) -> List[DevelopmentPattern]:
        """Analyze overall development trajectory"""
        patterns = []

        if len(integral_data) < 3:
            return patterns

        # Track overall development score progression
        development_scores = [data[1]["overall_score"] for data in integral_data]
        trend = self._calculate_trend(development_scores)

        if abs(trend) > 0.1:  # Significant development trend
            patterns.append(DevelopmentPattern(
                user_id=integral_data[0][0].user_id,
                pattern_type="development_trajectory",
                description=f"Overall integral development has been {'progressing' if trend > 0 else 'regressing'} "
                           f"with a trend of {trend:.2f} per assessment",
                supporting_assessments=[data[0].id for data in integral_data],
                trend_direction="improving" if trend > 0 else "declining",
                confidence_score=min(0.9, abs(trend) * 3),
                recommendations=self._get_trajectory_recommendations(trend)
            ))

        return patterns

    def _analyze_balance_evolution(self, integral_data: List[Tuple]) -> List[DevelopmentPattern]:
        """Analyze how dimensional balance evolves over time"""
        patterns = []

        balance_scores = [data[1]["balance_analysis"]["balance_score"] for data in integral_data]
        balance_trend = self._calculate_trend(balance_scores)

        if abs(balance_trend) > 0.05:  # Significant balance trend
            patterns.append(DevelopmentPattern(
                user_id=integral_data[0][0].user_id,
                pattern_type="balance_evolution",
                description=f"Dimensional balance has been {'improving' if balance_trend > 0 else 'declining'} "
                           f"over time (trend: {balance_trend:.3f})",
                supporting_assessments=[data[0].id for data in integral_data],
                trend_direction="improving" if balance_trend > 0 else "declining",
                confidence_score=min(0.8, abs(balance_trend) * 10),
                recommendations=[
                    "Continue practices that promote balanced development" if balance_trend > 0 else
                    "Focus on addressing dimensional imbalances",
                    "Monitor which dimensions are falling behind",
                    "Integrate practices that develop multiple dimensions simultaneously",
                ]
            ))

        return patterns

    def _analyze_integration_progress(self, integral_data: List[Tuple]) -> List[DevelopmentPattern]:
        """Analyze integration development progress"""
        patterns = []

        integration_scores = [data[1]["integration_level"]["integration_score"] for data in integral_data]
        integration_trend = self._calculate_trend(integration_scores)

        if integration_trend > 0.1:  # Positive integration progress
            patterns.append(DevelopmentPattern(
                user_id=integral_data[0][0].user_id,
                pattern_type="integration_progress",
                description=f"Integration level has been steadily improving (trend: {integration_trend:.2f})",
                supporting_assessments=[data[0].id for data in integral_data],
                trend_direction="improving",
                confidence_score=min(0.9, integration_trend * 2),
                recommendations=[
                    "Continue your integrated development approach",
                    "Consider taking on more complex challenges that require all dimensions",
                    "Share your integration insights with others",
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
        """Get recommendations based on development trajectory"""
        if trend > 0:
            return [
                "Continue current development practices",
                "Consider increasing the challenge level of your practices",
                "Share your growth insights with others",
                "Set new developmental goals for continued progress",
            ]
        else:
            return [
                "Review what may be blocking your development",
                "Return to foundational practices that previously worked",
                "Consider getting support from a mentor or coach",
                "Reassess your development priorities and focus areas",
            ]