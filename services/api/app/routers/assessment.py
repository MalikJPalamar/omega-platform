"""
OMEGA Assessment API Routes

FastAPI routes for the three assessment frameworks:
- Flow Daily Assessment
- Integral Radar Assessment
- GRIT Assessment
"""

from datetime import datetime, timedelta
from typing import List, Optional
from uuid import UUID, uuid4

from fastapi import APIRouter, HTTPException, Depends, Query
from fastapi.responses import JSONResponse

from app.schemas.assessment import (
    FlowDailyAssessmentRequest,
    FlowDailyAssessmentResponse,
    IntegralRadarAssessmentRequest,
    IntegralRadarAssessmentResponse,
    GRITAssessmentRequest,
    GRITAssessmentResponse,
    AssessmentHistoryResponse,
    DashboardSummaryResponse,
    AssessmentQueryParams,
)
from app.models.assessment import (
    FlowDailyAssessment,
    IntegralRadarAssessment,
    GRITAssessment,
    AssessmentType,
)
from app.services.assessment.flow_engine import FlowAssessmentEngine
from app.services.assessment.integral_engine import IntegralAssessmentEngine
from app.services.assessment.grit_engine import GRITAssessmentEngine


router = APIRouter(prefix="/api/v1/assessment", tags=["assessment"])

# Initialize assessment engines
flow_engine = FlowAssessmentEngine()
integral_engine = IntegralAssessmentEngine()
grit_engine = GRITAssessmentEngine()

# Temporary in-memory storage (replace with database in production)
assessments_db = {}
insights_db = {}
patterns_db = {}


def get_current_user_id() -> UUID:
    """Temporary user ID generator - replace with real auth"""
    return uuid4()


@router.post("/flow/daily", response_model=FlowDailyAssessmentResponse)
async def create_flow_assessment(
    request: FlowDailyAssessmentRequest,
    user_id: UUID = Depends(get_current_user_id)
):
    """Create a new Flow daily assessment"""

    # Create assessment model
    assessment = FlowDailyAssessment(
        user_id=user_id,
        struggle_score=request.struggle_score,
        release_score=request.release_score,
        flow_score=request.flow_score,
        recovery_score=request.recovery_score,
        triggers_present=request.triggers_present,
        blockers_present=request.blockers_present,
        activity_category=request.activity_category,
        duration_minutes=request.duration_minutes,
        energy_level=request.energy_level,
        stress_level=request.stress_level,
        notes=request.notes,
    )

    # Calculate flow scores
    flow_scores = flow_engine.calculate_flow_score(assessment)

    # Generate insights
    insights = flow_engine.generate_insights(assessment, flow_scores)

    # Store assessment and insights
    assessments_db[assessment.id] = assessment
    for insight in insights:
        insights_db[insight.id] = insight

    # Create response
    response = FlowDailyAssessmentResponse(
        id=assessment.id,
        user_id=assessment.user_id,
        assessment_type=assessment.assessment_type,
        created_at=assessment.created_at,
        updated_at=assessment.updated_at,
        notes=assessment.notes,
        struggle_score=assessment.struggle_score,
        release_score=assessment.release_score,
        flow_score=assessment.flow_score,
        recovery_score=assessment.recovery_score,
        triggers_present=assessment.triggers_present,
        blockers_present=assessment.blockers_present,
        activity_category=assessment.activity_category,
        duration_minutes=assessment.duration_minutes,
        energy_level=assessment.energy_level,
        stress_level=assessment.stress_level,
        overall_flow_score=flow_scores["overall_score"],
        flow_state_achieved=flow_scores["flow_state_achieved"],
    )

    return response


@router.post("/integral/radar", response_model=IntegralRadarAssessmentResponse)
async def create_integral_assessment(
    request: IntegralRadarAssessmentRequest,
    user_id: UUID = Depends(get_current_user_id)
):
    """Create a new Integral radar assessment"""

    # Create assessment model
    assessment = IntegralRadarAssessment(
        user_id=user_id,
        wake_up_score=request.wake_up_score,
        grow_up_score=request.grow_up_score,
        clean_up_score=request.clean_up_score,
        open_up_score=request.open_up_score,
        show_up_score=request.show_up_score,
        primary_focus=request.primary_focus,
        secondary_focus=request.secondary_focus,
        growth_edges=request.growth_edges,
        reflection_responses=request.reflection_responses,
        notes=request.notes,
    )

    # Calculate integral scores
    integral_scores = integral_engine.calculate_integral_scores(assessment)

    # Generate insights
    insights = integral_engine.generate_insights(assessment, integral_scores)

    # Store assessment and insights
    assessments_db[assessment.id] = assessment
    for insight in insights:
        insights_db[insight.id] = insight

    # Create response
    response = IntegralRadarAssessmentResponse(
        id=assessment.id,
        user_id=assessment.user_id,
        assessment_type=assessment.assessment_type,
        created_at=assessment.created_at,
        updated_at=assessment.updated_at,
        notes=assessment.notes,
        wake_up_score=assessment.wake_up_score,
        grow_up_score=assessment.grow_up_score,
        clean_up_score=assessment.clean_up_score,
        open_up_score=assessment.open_up_score,
        show_up_score=assessment.show_up_score,
        primary_focus=assessment.primary_focus,
        secondary_focus=assessment.secondary_focus,
        growth_edges=assessment.growth_edges,
        reflection_responses=assessment.reflection_responses,
        overall_development_score=integral_scores["overall_score"],
        most_developed_dimension=max(integral_scores["dimension_scores"], key=integral_scores["dimension_scores"].get),
        least_developed_dimension=min(integral_scores["dimension_scores"], key=integral_scores["dimension_scores"].get),
    )

    return response


@router.post("/grit", response_model=GRITAssessmentResponse)
async def create_grit_assessment(
    request: GRITAssessmentRequest,
    user_id: UUID = Depends(get_current_user_id)
):
    """Create a new GRIT assessment"""

    # Create assessment model
    assessment = GRITAssessment(
        user_id=user_id,
        consistency_score=request.consistency_score,
        perseverance_score=request.perseverance_score,
        passion_score=request.passion_score,
        resilience_score=request.resilience_score,
        current_challenge=request.current_challenge,
        challenge_duration_days=request.challenge_duration_days,
        previous_similar_challenges=request.previous_similar_challenges,
        coping_strategies=request.coping_strategies,
        support_systems=request.support_systems,
        notes=request.notes,
    )

    # Calculate GRIT scores
    grit_scores = grit_engine.calculate_grit_scores(assessment)

    # Generate insights
    insights = grit_engine.generate_insights(assessment, grit_scores)

    # Store assessment and insights
    assessments_db[assessment.id] = assessment
    for insight in insights:
        insights_db[insight.id] = insight

    # Create response
    response = GRITAssessmentResponse(
        id=assessment.id,
        user_id=assessment.user_id,
        assessment_type=assessment.assessment_type,
        created_at=assessment.created_at,
        updated_at=assessment.updated_at,
        notes=assessment.notes,
        consistency_score=assessment.consistency_score,
        perseverance_score=assessment.perseverance_score,
        passion_score=assessment.passion_score,
        resilience_score=assessment.resilience_score,
        current_challenge=assessment.current_challenge,
        challenge_duration_days=assessment.challenge_duration_days,
        previous_similar_challenges=assessment.previous_similar_challenges,
        coping_strategies=assessment.coping_strategies,
        support_systems=assessment.support_systems,
        overall_grit_score=grit_scores["overall_grit_score"],
        grit_level=grit_scores["grit_level"]["level"],
    )

    return response


@router.get("/history", response_model=List[dict])
async def get_assessment_history(
    user_id: UUID = Depends(get_current_user_id),
    assessment_type: Optional[AssessmentType] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
):
    """Get user's assessment history with filtering and pagination"""

    # Filter assessments for user
    user_assessments = [
        assessment for assessment in assessments_db.values()
        if assessment.user_id == user_id
    ]

    # Apply filters
    if assessment_type:
        user_assessments = [a for a in user_assessments if a.assessment_type == assessment_type]

    if start_date:
        user_assessments = [a for a in user_assessments if a.created_at >= start_date]

    if end_date:
        user_assessments = [a for a in user_assessments if a.created_at <= end_date]

    # Sort by created_at descending
    user_assessments.sort(key=lambda x: x.created_at, reverse=True)

    # Apply pagination
    paginated_assessments = user_assessments[offset:offset + limit]

    # Convert to response format
    response_data = []
    for assessment in paginated_assessments:
        assessment_dict = assessment.model_dump()
        assessment_dict["created_at"] = assessment_dict["created_at"].isoformat()
        assessment_dict["updated_at"] = assessment_dict["updated_at"].isoformat()
        response_data.append(assessment_dict)

    return response_data


@router.get("/insights/{assessment_id}")
async def get_assessment_insights(
    assessment_id: UUID,
    user_id: UUID = Depends(get_current_user_id)
):
    """Get insights for a specific assessment"""

    # Verify assessment exists and belongs to user
    if assessment_id not in assessments_db:
        raise HTTPException(status_code=404, detail="Assessment not found")

    assessment = assessments_db[assessment_id]
    if assessment.user_id != user_id:
        raise HTTPException(status_code=403, detail="Access denied")

    # Get insights for this assessment
    assessment_insights = [
        insight for insight in insights_db.values()
        if insight.assessment_id == assessment_id
    ]

    # Convert to response format
    insights_data = []
    for insight in assessment_insights:
        insight_dict = insight.model_dump()
        insight_dict["created_at"] = insight_dict["created_at"].isoformat()
        insights_data.append(insight_dict)

    return {"assessment_id": assessment_id, "insights": insights_data}


@router.get("/dashboard", response_model=DashboardSummaryResponse)
async def get_dashboard_summary(
    user_id: UUID = Depends(get_current_user_id)
):
    """Get integrated dashboard summary across all assessment types"""

    # Get user's assessments
    user_assessments = [
        assessment for assessment in assessments_db.values()
        if assessment.user_id == user_id
    ]

    if not user_assessments:
        raise HTTPException(status_code=404, detail="No assessments found")

    # Group by assessment type
    flow_assessments = [a for a in user_assessments if a.assessment_type == AssessmentType.FLOW_DAILY]
    integral_assessments = [a for a in user_assessments if a.assessment_type == AssessmentType.INTEGRAL_RADAR]
    grit_assessments = [a for a in user_assessments if a.assessment_type == AssessmentType.GRIT_ASSESSMENT]

    # Get latest assessments
    latest_flow = max(flow_assessments, key=lambda x: x.created_at) if flow_assessments else None
    latest_integral = max(integral_assessments, key=lambda x: x.created_at) if integral_assessments else None
    latest_grit = max(grit_assessments, key=lambda x: x.created_at) if grit_assessments else None

    # Calculate trends (simplified - last 7 days vs previous 7 days)
    now = datetime.utcnow()
    week_ago = now - timedelta(days=7)
    two_weeks_ago = now - timedelta(days=14)

    # Flow trends
    recent_flow = [a for a in flow_assessments if a.created_at >= week_ago]
    previous_flow = [a for a in flow_assessments if two_weeks_ago <= a.created_at < week_ago]

    flow_trends = {}
    if recent_flow and previous_flow:
        recent_avg = sum(a.flow_score for a in recent_flow) / len(recent_flow)
        previous_avg = sum(a.flow_score for a in previous_flow) / len(previous_flow)
        flow_trends["flow_score_trend"] = round(recent_avg - previous_avg, 2)

    # Integral trends
    integral_trends = {}
    if len(integral_assessments) >= 2:
        latest_score = integral_engine.calculate_integral_scores(integral_assessments[-1])["overall_score"]
        previous_score = integral_engine.calculate_integral_scores(integral_assessments[-2])["overall_score"]
        integral_trends["development_trend"] = round(latest_score - previous_score, 2)

    # GRIT trends
    grit_trends = {}
    if len(grit_assessments) >= 2:
        latest_score = grit_engine.calculate_grit_scores(grit_assessments[-1])["overall_grit_score"]
        previous_score = grit_engine.calculate_grit_scores(grit_assessments[-2])["overall_grit_score"]
        grit_trends["grit_trend"] = round(latest_score - previous_score, 2)

    # Get priority insights (latest from each assessment type)
    priority_insights = []
    if latest_flow:
        flow_insights = [i for i in insights_db.values() if i.assessment_id == latest_flow.id]
        priority_insights.extend(flow_insights[:2])  # Top 2

    if latest_integral:
        integral_insights = [i for i in insights_db.values() if i.assessment_id == latest_integral.id]
        priority_insights.extend(integral_insights[:2])  # Top 2

    if latest_grit:
        grit_insights = [i for i in insights_db.values() if i.assessment_id == latest_grit.id]
        priority_insights.extend(grit_insights[:2])  # Top 2

    # Calculate engagement metrics
    assessment_frequency = {
        "flow_weekly": len([a for a in flow_assessments if a.created_at >= week_ago]),
        "integral_monthly": len([a for a in integral_assessments if a.created_at >= now - timedelta(days=30)]),
        "grit_monthly": len([a for a in grit_assessments if a.created_at >= now - timedelta(days=30)]),
    }

    # Simple consistency score based on assessment frequency
    consistency_score = min(1.0, (
        assessment_frequency["flow_weekly"] / 7 +
        assessment_frequency["integral_monthly"] / 4 +
        assessment_frequency["grit_monthly"] / 4
    ) / 3)

    # Convert latest assessments to response format
    latest_flow_response = None
    if latest_flow:
        flow_scores = flow_engine.calculate_flow_score(latest_flow)
        latest_flow_response = FlowDailyAssessmentResponse(
            id=latest_flow.id,
            user_id=latest_flow.user_id,
            assessment_type=latest_flow.assessment_type,
            created_at=latest_flow.created_at,
            updated_at=latest_flow.updated_at,
            notes=latest_flow.notes,
            struggle_score=latest_flow.struggle_score,
            release_score=latest_flow.release_score,
            flow_score=latest_flow.flow_score,
            recovery_score=latest_flow.recovery_score,
            triggers_present=latest_flow.triggers_present,
            blockers_present=latest_flow.blockers_present,
            activity_category=latest_flow.activity_category,
            duration_minutes=latest_flow.duration_minutes,
            energy_level=latest_flow.energy_level,
            stress_level=latest_flow.stress_level,
            overall_flow_score=flow_scores["overall_score"],
            flow_state_achieved=flow_scores["flow_state_achieved"],
        )

    latest_integral_response = None
    if latest_integral:
        integral_scores = integral_engine.calculate_integral_scores(latest_integral)
        latest_integral_response = IntegralRadarAssessmentResponse(
            id=latest_integral.id,
            user_id=latest_integral.user_id,
            assessment_type=latest_integral.assessment_type,
            created_at=latest_integral.created_at,
            updated_at=latest_integral.updated_at,
            notes=latest_integral.notes,
            wake_up_score=latest_integral.wake_up_score,
            grow_up_score=latest_integral.grow_up_score,
            clean_up_score=latest_integral.clean_up_score,
            open_up_score=latest_integral.open_up_score,
            show_up_score=latest_integral.show_up_score,
            primary_focus=latest_integral.primary_focus,
            secondary_focus=latest_integral.secondary_focus,
            growth_edges=latest_integral.growth_edges,
            reflection_responses=latest_integral.reflection_responses,
            overall_development_score=integral_scores["overall_score"],
            most_developed_dimension=max(integral_scores["dimension_scores"], key=integral_scores["dimension_scores"].get),
            least_developed_dimension=min(integral_scores["dimension_scores"], key=integral_scores["dimension_scores"].get),
        )

    latest_grit_response = None
    if latest_grit:
        grit_scores = grit_engine.calculate_grit_scores(latest_grit)
        latest_grit_response = GRITAssessmentResponse(
            id=latest_grit.id,
            user_id=latest_grit.user_id,
            assessment_type=latest_grit.assessment_type,
            created_at=latest_grit.created_at,
            updated_at=latest_grit.updated_at,
            notes=latest_grit.notes,
            consistency_score=latest_grit.consistency_score,
            perseverance_score=latest_grit.perseverance_score,
            passion_score=latest_grit.passion_score,
            resilience_score=latest_grit.resilience_score,
            current_challenge=latest_grit.current_challenge,
            challenge_duration_days=latest_grit.challenge_duration_days,
            previous_similar_challenges=latest_grit.previous_similar_challenges,
            coping_strategies=latest_grit.coping_strategies,
            support_systems=latest_grit.support_systems,
            overall_grit_score=grit_scores["overall_grit_score"],
            grit_level=grit_scores["grit_level"]["level"],
        )

    # Create dashboard response
    response = DashboardSummaryResponse(
        user_id=user_id,
        generated_at=now,
        latest_flow_assessment=latest_flow_response,
        latest_integral_assessment=latest_integral_response,
        latest_grit_assessment=latest_grit_response,
        flow_trends=flow_trends,
        integral_trends=integral_trends,
        grit_trends=grit_trends,
        priority_insights=[
            {
                "id": insight.id,
                "assessment_id": insight.assessment_id,
                "insight_type": insight.insight_type,
                "title": insight.title,
                "description": insight.description,
                "confidence_score": insight.confidence_score,
                "actionable_recommendations": insight.actionable_recommendations,
                "created_at": insight.created_at,
            }
            for insight in priority_insights
        ],
        development_patterns=[],  # Implement pattern analysis in next iteration
        recommended_actions=[
            "Complete your daily flow check-in",
            "Review insights from your latest assessments",
            "Consider taking the integral radar assessment",
        ],
        assessment_frequency=assessment_frequency,
        consistency_score=round(consistency_score, 2),
        growth_momentum=round(sum([
            flow_trends.get("flow_score_trend", 0),
            integral_trends.get("development_trend", 0),
            grit_trends.get("grit_trend", 0),
        ]) / 3, 2),
    )

    return response


@router.get("/analytics/patterns")
async def get_development_patterns(
    user_id: UUID = Depends(get_current_user_id),
    days: int = Query(30, ge=7, le=365)
):
    """Get development patterns analysis across all assessments"""

    # Get user's assessments from the specified time period
    cutoff_date = datetime.utcnow() - timedelta(days=days)
    user_assessments = [
        assessment for assessment in assessments_db.values()
        if assessment.user_id == user_id and assessment.created_at >= cutoff_date
    ]

    if not user_assessments:
        return {"patterns": [], "message": "Insufficient data for pattern analysis"}

    # Group by assessment type for pattern analysis
    flow_assessments = [a for a in user_assessments if isinstance(a, FlowDailyAssessment)]
    integral_assessments = [a for a in user_assessments if isinstance(a, IntegralRadarAssessment)]
    grit_assessments = [a for a in user_assessments if isinstance(a, GRITAssessment)]

    all_patterns = []

    # Analyze patterns for each assessment type
    if len(flow_assessments) >= 3:
        flow_patterns = flow_engine.analyze_flow_patterns(flow_assessments, days)
        all_patterns.extend(flow_patterns)

    if len(integral_assessments) >= 2:
        integral_patterns = integral_engine.analyze_integral_patterns(integral_assessments)
        all_patterns.extend(integral_patterns)

    if len(grit_assessments) >= 2:
        grit_patterns = grit_engine.analyze_grit_patterns(grit_assessments)
        all_patterns.extend(grit_patterns)

    # Convert patterns to response format
    patterns_data = []
    for pattern in all_patterns:
        pattern_dict = pattern.model_dump()
        pattern_dict["created_at"] = pattern_dict["created_at"].isoformat()
        pattern_dict["last_updated"] = pattern_dict["last_updated"].isoformat()
        patterns_data.append(pattern_dict)

    return {
        "patterns": patterns_data,
        "analysis_period_days": days,
        "total_assessments": len(user_assessments),
        "pattern_count": len(patterns_data),
    }


@router.delete("/assessments/{assessment_id}")
async def delete_assessment(
    assessment_id: UUID,
    user_id: UUID = Depends(get_current_user_id)
):
    """Delete a specific assessment"""

    # Verify assessment exists and belongs to user
    if assessment_id not in assessments_db:
        raise HTTPException(status_code=404, detail="Assessment not found")

    assessment = assessments_db[assessment_id]
    if assessment.user_id != user_id:
        raise HTTPException(status_code=403, detail="Access denied")

    # Delete assessment and related insights
    del assessments_db[assessment_id]

    # Delete related insights
    related_insights = [
        insight_id for insight_id, insight in insights_db.items()
        if insight.assessment_id == assessment_id
    ]
    for insight_id in related_insights:
        del insights_db[insight_id]

    return {"message": "Assessment deleted successfully", "assessment_id": assessment_id}