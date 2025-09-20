"""
OMEGA Assessments Page
Interactive assessment taking and history viewing
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
import json

from utils.api_client import OmegaAPIClient


def show_assessments(api_url: str):
    """Show the assessments page"""

    st.header("📋 Assessments")

    # Initialize API client
    api_client = OmegaAPIClient(api_url)

    # Create tabs for different assessment types
    tab1, tab2, tab3, tab4 = st.tabs(["🌊 Flow Daily", "🧘 Integral Radar", "💪 GRIT Assessment", "📊 History"])

    with tab1:
        show_flow_assessment(api_client)

    with tab2:
        show_integral_assessment(api_client)

    with tab3:
        show_grit_assessment(api_client)

    with tab4:
        show_assessment_history(api_client)


def show_flow_assessment(api_client):
    """Show Flow daily assessment form"""

    st.subheader("🌊 Flow State Daily Check-in")
    st.markdown("*Track your flow state across the four key dimensions*")

    with st.form("flow_assessment"):
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### Core Dimensions")

            struggle_score = st.slider(
                "**Struggle** - Level of optimal challenge",
                min_value=1, max_value=5, value=3,
                help="1 = Too easy (bored), 3 = Just right, 5 = Too hard (anxious)"
            )

            release_score = st.slider(
                "**Release** - Ability to let go and trust",
                min_value=1, max_value=5, value=3,
                help="How well you released control and trusted the process"
            )

            flow_score = st.slider(
                "**Flow** - Experience of effortless focus",
                min_value=1, max_value=5, value=3,
                help="Level of deep focus and absorption in the activity"
            )

            recovery_score = st.slider(
                "**Recovery** - Quality of rest and integration",
                min_value=1, max_value=5, value=3,
                help="How well you recovered and integrated the experience"
            )

        with col2:
            st.markdown("### Context & Details")

            activity_category = st.selectbox(
                "Activity Category",
                ["Work/Coding", "Learning", "Creative", "Physical", "Social", "Meditation", "Other"]
            )

            duration_minutes = st.number_input(
                "Duration (minutes)",
                min_value=5, max_value=480, value=60, step=5
            )

            col_a, col_b = st.columns(2)
            with col_a:
                energy_level = st.select_slider(
                    "Energy Level",
                    options=[1, 2, 3, 4, 5],
                    value=3,
                    format_func=lambda x: ["😴", "😐", "😊", "⚡", "🔥"][x-1]
                )

            with col_b:
                stress_level = st.select_slider(
                    "Stress Level",
                    options=[1, 2, 3, 4, 5],
                    value=2,
                    format_func=lambda x: ["😌", "🙂", "😐", "😰", "🤯"][x-1]
                )

            st.markdown("### Flow Triggers Present")
            triggers = st.multiselect(
                "Select active flow triggers",
                ["clear_goals", "immediate_feedback", "challenge_skills_balance",
                 "deep_concentration", "present_moment", "intrinsic_motivation"],
                format_func=lambda x: x.replace("_", " ").title()
            )

            st.markdown("### Flow Blockers Present")
            blockers = st.multiselect(
                "Select any flow blockers",
                ["multitasking", "interruptions", "unclear_goals",
                 "lack_feedback", "external_distractions", "negative_self_talk"],
                format_func=lambda x: x.replace("_", " ").title()
            )

            notes = st.text_area(
                "Notes (optional)",
                placeholder="Any additional observations or context..."
            )

        submitted = st.form_submit_button("💾 Submit Assessment", use_container_width=True)

        if submitted:
            # Prepare assessment data
            assessment_data = {
                "struggle_score": struggle_score,
                "release_score": release_score,
                "flow_score": flow_score,
                "recovery_score": recovery_score,
                "triggers_present": triggers,
                "blockers_present": blockers,
                "activity_category": activity_category.lower().replace("/", "_"),
                "duration_minutes": duration_minutes,
                "energy_level": energy_level,
                "stress_level": stress_level,
                "notes": notes if notes else None
            }

            # Submit assessment
            try:
                result = api_client.create_flow_assessment(assessment_data)
                if result:
                    st.success("✅ Flow assessment submitted successfully!")

                    # Show results
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Overall Flow Score", f"{result.get('overall_flow_score', 0):.1f}/5")
                    with col2:
                        flow_achieved = result.get('flow_state_achieved', False)
                        st.metric("Flow State", "✅ Achieved" if flow_achieved else "⚠️ Not Achieved")
                    with col3:
                        st.metric("Assessment ID", f"#{str(result.get('id', 'N/A'))[:8]}...")

                    # Show insights
                    st.markdown("### 💡 Insights")
                    if flow_achieved:
                        st.success("🎉 Congratulations! You achieved a flow state. Note the conditions that led to this success.")
                    else:
                        st.info("💭 Flow state not quite achieved. Consider adjusting challenge level or removing blockers.")

                else:
                    st.error("❌ Failed to submit assessment. Please try again.")

            except Exception as e:
                st.error(f"❌ Error submitting assessment: {str(e)}")


def show_integral_assessment(api_client):
    """Show Integral radar assessment form"""

    st.subheader("🧘 Integral Development Radar")
    st.markdown("*Assess your development across the five dimensions of wholeness*")

    with st.form("integral_assessment"):
        st.markdown("### Five Dimensions Assessment")
        st.caption("Rate each dimension on a scale of 1-10 based on your current level of development")

        col1, col2 = st.columns(2)

        with col1:
            wake_up_score = st.slider(
                "**Wake Up** - Consciousness & Awareness",
                min_value=1, max_value=10, value=7,
                help="Contemplative practice, awareness of consciousness states, witness perspective"
            )

            grow_up_score = st.slider(
                "**Grow Up** - Cognitive Development",
                min_value=1, max_value=10, value=8,
                help="Developmental complexity, perspective-taking, systems thinking"
            )

            clean_up_score = st.slider(
                "**Clean Up** - Emotional Integration",
                min_value=1, max_value=10, value=6,
                help="Shadow work, therapy, emotional regulation, psychological health"
            )

        with col2:
            open_up_score = st.slider(
                "**Open Up** - Heart & Relationships",
                min_value=1, max_value=10, value=7,
                help="Love, compassion, heart opening, relational intelligence"
            )

            show_up_score = st.slider(
                "**Show Up** - Service & Contribution",
                min_value=1, max_value=10, value=9,
                help="Service, mission, authentic contribution to the world"
            )

        st.markdown("### Development Focus")

        col1, col2 = st.columns(2)
        with col1:
            primary_focus = st.selectbox(
                "Primary Development Focus",
                ["wake_up", "grow_up", "clean_up", "open_up", "show_up"],
                format_func=lambda x: x.replace("_", " ").title()
            )

        with col2:
            secondary_focus = st.selectbox(
                "Secondary Development Focus",
                ["wake_up", "grow_up", "clean_up", "open_up", "show_up"],
                format_func=lambda x: x.replace("_", " ").title()
            )

        growth_edges = st.multiselect(
            "Growth Edges",
            ["Meditation practice", "Shadow work", "Emotional intelligence",
             "Systems thinking", "Heart opening", "Service orientation"],
            help="Areas where you're actively working on development"
        )

        st.markdown("### Reflection Questions")

        reflection_responses = {}
        reflection_responses["biggest_challenge"] = st.text_area(
            "What's your biggest development challenge right now?",
            placeholder="Describe the main obstacle or area of struggle in your growth..."
        )

        reflection_responses["greatest_strength"] = st.text_area(
            "What's your greatest developmental strength?",
            placeholder="What dimension or capacity do you feel most developed in..."
        )

        notes = st.text_area(
            "Additional Notes",
            placeholder="Any other insights or observations about your integral development..."
        )

        submitted = st.form_submit_button("💾 Submit Assessment", use_container_width=True)

        if submitted:
            # Prepare assessment data
            assessment_data = {
                "wake_up_score": wake_up_score,
                "grow_up_score": grow_up_score,
                "clean_up_score": clean_up_score,
                "open_up_score": open_up_score,
                "show_up_score": show_up_score,
                "primary_focus": primary_focus,
                "secondary_focus": secondary_focus,
                "growth_edges": growth_edges,
                "reflection_responses": reflection_responses,
                "notes": notes if notes else None
            }

            # Submit assessment
            try:
                result = api_client.create_integral_assessment(assessment_data)
                if result:
                    st.success("✅ Integral assessment submitted successfully!")

                    # Show results
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Overall Development", f"{result.get('overall_development_score', 0):.1f}/10")
                    with col2:
                        st.metric("Strongest Dimension", result.get('most_developed_dimension', 'N/A').replace('_', ' ').title())
                    with col3:
                        st.metric("Growth Edge", result.get('least_developed_dimension', 'N/A').replace('_', ' ').title())

                    # Show radar chart
                    dimensions = ['Wake Up', 'Grow Up', 'Clean Up', 'Open Up', 'Show Up']
                    scores = [wake_up_score, grow_up_score, clean_up_score, open_up_score, show_up_score]

                    fig = go.Figure()
                    fig.add_trace(go.Scatterpolar(
                        r=scores,
                        theta=dimensions,
                        fill='toself',
                        name='Your Development Profile'
                    ))

                    fig.update_layout(
                        polar=dict(radialaxis=dict(visible=True, range=[0, 10])),
                        showlegend=True,
                        title="Your Integral Development Radar"
                    )

                    st.plotly_chart(fig, use_container_width=True)

                else:
                    st.error("❌ Failed to submit assessment. Please try again.")

            except Exception as e:
                st.error(f"❌ Error submitting assessment: {str(e)}")


def show_grit_assessment(api_client):
    """Show GRIT assessment form"""

    st.subheader("💪 GRIT Assessment")
    st.markdown("*Evaluate your passion and perseverance for long-term goals*")

    with st.form("grit_assessment"):
        st.markdown("### GRIT Dimensions")
        st.caption("Rate each dimension on a scale of 1-7 based on Angela Duckworth's research")

        col1, col2 = st.columns(2)

        with col1:
            consistency_score = st.slider(
                "**Consistency** - Consistency of interests",
                min_value=1, max_value=7, value=6,
                help="How consistent your interests and passions are over time"
            )

            perseverance_score = st.slider(
                "**Perseverance** - Perseverance of effort",
                min_value=1, max_value=7, value=7,
                help="Your ability to persist despite obstacles and setbacks"
            )

        with col2:
            passion_score = st.slider(
                "**Passion** - Passion for long-term goals",
                min_value=1, max_value=7, value=6,
                help="How passionate you are about your long-term objectives"
            )

            resilience_score = st.slider(
                "**Resilience** - Resilience in face of failure",
                min_value=1, max_value=7, value=5,
                help="How well you bounce back from failures and setbacks"
            )

        st.markdown("### Current Challenge Context")

        current_challenge = st.text_input(
            "Current Challenge or Goal",
            value="Building the OMEGA platform coaching system",
            help="What significant challenge or long-term goal are you currently working on?"
        )

        col1, col2 = st.columns(2)
        with col1:
            challenge_duration_days = st.number_input(
                "Challenge Duration (days)",
                min_value=1, max_value=3650, value=14,
                help="How long have you been working on this challenge?"
            )

        with col2:
            num_similar_challenges = st.number_input(
                "Similar Past Challenges",
                min_value=0, max_value=20, value=2,
                help="Number of similar challenges you've faced before"
            )

        previous_challenges = st.text_area(
            "Previous Similar Challenges",
            value="Software architecture project\nTechnical documentation",
            help="List previous similar challenges (one per line)"
        ).strip().split('\n') if st.text_area(
            "Previous Similar Challenges",
            value="Software architecture project\nTechnical documentation",
            help="List previous similar challenges (one per line)"
        ).strip() else []

        st.markdown("### Support & Strategies")

        coping_strategies = st.multiselect(
            "Coping Strategies",
            ["Breaking down complex tasks", "Regular progress reviews", "Seeking feedback",
             "Meditation/mindfulness", "Physical exercise", "Talking to mentors",
             "Journaling", "Taking breaks", "Celebrating small wins"],
            default=["Breaking down complex tasks", "Regular progress reviews", "Seeking feedback"]
        )

        support_systems = st.multiselect(
            "Support Systems",
            ["Technical mentors", "Development team", "Online communities",
             "Family support", "Professional coach", "Peer group",
             "Therapist/counselor", "Spiritual community"],
            default=["Technical mentors", "Development team", "Online communities"]
        )

        notes = st.text_area(
            "Additional Notes",
            value="Maintaining focus on long-term vision while managing technical complexity",
            placeholder="Any additional context about your current situation..."
        )

        submitted = st.form_submit_button("💾 Submit Assessment", use_container_width=True)

        if submitted:
            # Prepare assessment data
            assessment_data = {
                "consistency_score": consistency_score,
                "perseverance_score": perseverance_score,
                "passion_score": passion_score,
                "resilience_score": resilience_score,
                "current_challenge": current_challenge,
                "challenge_duration_days": challenge_duration_days,
                "previous_similar_challenges": [c.strip() for c in previous_challenges if c.strip()],
                "coping_strategies": coping_strategies,
                "support_systems": support_systems,
                "notes": notes if notes else None
            }

            # Submit assessment
            try:
                result = api_client.create_grit_assessment(assessment_data)
                if result:
                    st.success("✅ GRIT assessment submitted successfully!")

                    # Show results
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Overall GRIT Score", f"{result.get('overall_grit_score', 0):.1f}/7")
                    with col2:
                        st.metric("GRIT Level", result.get('grit_level', 'N/A').title())
                    with col3:
                        st.metric("Assessment ID", f"#{str(result.get('id', 'N/A'))[:8]}...")

                    # Show GRIT breakdown
                    grit_components = ['Consistency', 'Perseverance', 'Passion', 'Resilience']
                    scores = [consistency_score, perseverance_score, passion_score, resilience_score]

                    fig = px.bar(
                        x=grit_components,
                        y=scores,
                        title="Your GRIT Profile",
                        color=scores,
                        color_continuous_scale="Viridis",
                        range_color=[0, 7]
                    )

                    fig.update_layout(height=400, yaxis=dict(range=[0, 7]))
                    st.plotly_chart(fig, use_container_width=True)

                else:
                    st.error("❌ Failed to submit assessment. Please try again.")

            except Exception as e:
                st.error(f"❌ Error submitting assessment: {str(e)}")


def show_assessment_history(api_client):
    """Show assessment history and trends"""

    st.subheader("📊 Assessment History")

    # Time period selector
    col1, col2, col3 = st.columns([2, 2, 1])

    with col1:
        time_period = st.selectbox(
            "Time Period",
            ["Last 7 days", "Last 30 days", "Last 90 days", "All time"],
            index=1
        )

    with col2:
        assessment_type = st.selectbox(
            "Assessment Type",
            ["All Types", "Flow Daily", "Integral Radar", "GRIT Assessment"]
        )

    with col3:
        if st.button("🔄 Refresh"):
            st.rerun()

    # Mock assessment history data
    history_data = {
        "Flow Daily": [
            {"date": "2025-09-19", "score": 4.2, "notes": "Good coding session"},
            {"date": "2025-09-17", "score": 3.8, "notes": "Interrupted by meetings"},
            {"date": "2025-09-15", "score": 4.5, "notes": "Deep work morning"},
            {"date": "2025-09-13", "score": 3.9, "notes": "Moderate focus"},
            {"date": "2025-09-11", "score": 4.1, "notes": "Creative problem solving"},
        ],
        "Integral Radar": [
            {"date": "2025-09-18", "score": 7.4, "focus": "clean_up"},
            {"date": "2025-09-10", "score": 7.2, "focus": "show_up"},
            {"date": "2025-09-03", "score": 7.0, "focus": "grow_up"},
        ],
        "GRIT Assessment": [
            {"date": "2025-09-19", "score": 6.1, "challenge": "OMEGA platform"},
            {"date": "2025-09-12", "score": 5.9, "challenge": "Code architecture"},
            {"date": "2025-09-05", "score": 6.0, "challenge": "System design"},
        ]
    }

    if assessment_type == "All Types":
        # Show combined overview
        st.markdown("### Overview Dashboard")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Total Assessments", "13", "3 this week")
            st.metric("Avg Flow Score", "4.1/5", "+0.2")

        with col2:
            st.metric("Latest Integral", "7.4/10", "+0.2")
            st.metric("Development Stage", "Established", "")

        with col3:
            st.metric("Latest GRIT", "6.1/7", "+0.1")
            st.metric("GRIT Level", "Exceptional", "")

        # Trends chart
        st.markdown("### Trends")
        dates = pd.date_range(start='2025-09-01', end='2025-09-19', freq='2D')
        flow_trend = [3.8, 4.0, 3.9, 4.2, 4.1, 3.8, 4.3, 4.0, 4.2, 4.5]

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=dates, y=flow_trend,
            mode='lines+markers',
            name='Flow Score Trend',
            line=dict(color='#1f77b4', width=3)
        ))

        fig.update_layout(
            title="Assessment Trends",
            xaxis_title="Date",
            yaxis_title="Score",
            height=300
        )

        st.plotly_chart(fig, use_container_width=True)

    else:
        # Show specific assessment type history
        if assessment_type in history_data:
            st.markdown(f"### {assessment_type} History")

            # Convert to DataFrame for better display
            df = pd.DataFrame(history_data[assessment_type])

            # Display as table
            for idx, row in df.iterrows():
                with st.container():
                    col1, col2, col3 = st.columns([2, 1, 3])

                    with col1:
                        st.markdown(f"**{row['date']}**")

                    with col2:
                        st.metric("Score", f"{row['score']}")

                    with col3:
                        if 'notes' in row:
                            st.markdown(f"*{row['notes']}*")
                        elif 'focus' in row:
                            st.markdown(f"Focus: **{row['focus'].replace('_', ' ').title()}**")
                        elif 'challenge' in row:
                            st.markdown(f"Challenge: **{row['challenge']}**")

                    st.markdown("---")

    # Export options
    st.markdown("### Export Data")
    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("📊 Export to CSV"):
            st.info("Export functionality would be implemented here")

    with col2:
        if st.button("📈 Generate Report"):
            st.info("Report generation would be implemented here")

    with col3:
        if st.button("📤 Share Progress"):
            st.info("Sharing functionality would be implemented here")