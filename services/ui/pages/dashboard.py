"""
OMEGA Dashboard Page
Integrated view of assessments, coaching, and development progress
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import httpx

from utils.api_client import OmegaAPIClient
from components.metric_cards import show_metric_cards
from components.progress_charts import show_progress_charts


def show_dashboard(api_url: str):
    """Show the main dashboard"""

    st.header("📊 Development Dashboard")

    # Initialize API client
    api_client = OmegaAPIClient(api_url)

    # Create columns for layout
    col1, col2, col3 = st.columns([2, 2, 1])

    with col1:
        st.subheader("Recent Activity")
        show_recent_activity(api_client)

    with col2:
        st.subheader("Development Trends")
        show_development_trends(api_client)

    with col3:
        st.subheader("Quick Actions")
        show_quick_actions(api_client)

    # Full width sections
    st.markdown("---")

    # Assessment overview
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("🌊 Flow State Progress")
        show_flow_overview(api_client)

    with col2:
        st.subheader("🧘 Integral Development")
        show_integral_overview(api_client)

    # Coaching and GRIT section
    st.markdown("---")
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("💪 GRIT & Resilience")
        show_grit_overview(api_client)

    with col2:
        st.subheader("🎯 Coaching Sessions")
        show_coaching_overview(api_client)


def show_recent_activity(api_client):
    """Show recent user activity"""

    # Mock recent activity data
    activities = [
        {"time": "2 hours ago", "type": "Flow Assessment", "score": "4.2/5", "icon": "🌊"},
        {"time": "1 day ago", "type": "Coaching Session", "duration": "35 min", "icon": "🎯"},
        {"time": "2 days ago", "type": "GRIT Assessment", "score": "6.1/7", "icon": "💪"},
        {"time": "3 days ago", "type": "Integral Radar", "score": "7.4/10", "icon": "🧘"},
        {"time": "5 days ago", "type": "Coaching Session", "duration": "28 min", "icon": "🎯"},
    ]

    for activity in activities:
        with st.container():
            col1, col2, col3 = st.columns([1, 4, 2])
            with col1:
                st.markdown(f"<div style='font-size: 1.5rem;'>{activity['icon']}</div>", unsafe_allow_html=True)
            with col2:
                st.markdown(f"**{activity['type']}**")
                st.caption(activity['time'])
            with col3:
                if 'score' in activity:
                    st.success(activity['score'])
                else:
                    st.info(activity['duration'])
            st.markdown("---")


def show_development_trends(api_client):
    """Show development trends chart"""

    # Mock trend data
    dates = pd.date_range(start='2025-09-01', end='2025-09-19', freq='D')
    flow_scores = [3.2, 3.4, 3.8, 4.1, 3.9, 4.3, 4.2, 4.5, 4.1, 4.0, 4.2, 4.4, 4.3, 4.6, 4.2, 4.1, 4.3, 4.5, 4.2]
    integral_scores = [6.8, 6.9, 7.1, 7.0, 7.2, 7.3, 7.1, 7.4, 7.2, 7.3, 7.5, 7.4, 7.6, 7.5, 7.7, 7.6, 7.8, 7.7, 7.4]
    grit_scores = [5.8, 5.9, 6.0, 6.1, 5.9, 6.2, 6.1, 6.3, 6.0, 6.2, 6.4, 6.3, 6.1, 6.5, 6.2, 6.3, 6.4, 6.6, 6.1]

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=dates,
        y=flow_scores,
        mode='lines+markers',
        name='Flow (0-5)',
        line=dict(color='#1f77b4', width=2),
        marker=dict(size=4)
    ))

    fig.add_trace(go.Scatter(
        x=dates,
        y=[score * 0.714 for score in integral_scores],  # Normalize to 0-5 scale
        mode='lines+markers',
        name='Integral (0-10)',
        line=dict(color='#ff7f0e', width=2),
        marker=dict(size=4)
    ))

    fig.add_trace(go.Scatter(
        x=dates,
        y=[score * 0.714 for score in grit_scores],  # Normalize to 0-5 scale
        mode='lines+markers',
        name='GRIT (0-7)',
        line=dict(color='#2ca02c', width=2),
        marker=dict(size=4)
    ))

    fig.update_layout(
        title="Development Progress (Last 19 Days)",
        xaxis_title="Date",
        yaxis_title="Normalized Score (0-5)",
        height=300,
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )

    st.plotly_chart(fig, use_container_width=True)


def show_quick_actions(api_client):
    """Show quick action buttons"""

    st.markdown("### Take Action")

    if st.button("🌊 Flow Check-In", use_container_width=True):
        st.switch_page("pages/assessments.py")

    if st.button("🎯 Start Coaching", use_container_width=True):
        st.switch_page("pages/coaching.py")

    if st.button("📊 View Analytics", use_container_width=True):
        st.switch_page("pages/analytics.py")

    st.markdown("---")

    # Quick stats
    st.markdown("### This Week")
    col1, col2 = st.columns(2)

    with col1:
        st.metric("Flow Sessions", "8", "2", delta_color="normal")

    with col2:
        st.metric("Coaching Hours", "2.1", "0.5", delta_color="normal")


def show_flow_overview(api_client):
    """Show Flow state overview"""

    # Mock flow data
    current_score = 4.2
    trend = "+0.3"

    # Create gauge chart for flow state
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=current_score,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': "Current Flow Level"},
        delta={'reference': 3.9, 'valueformat': "+.1f"},
        gauge={
            'axis': {'range': [None, 5]},
            'bar': {'color': "#1f77b4"},
            'steps': [
                {'range': [0, 2], 'color': "lightgray"},
                {'range': [2, 3.5], 'color': "yellow"},
                {'range': [3.5, 5], 'color': "lightgreen"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 4.5
            }
        }
    ))

    fig.update_layout(height=250, margin=dict(l=20, r=20, t=40, b=20))
    st.plotly_chart(fig, use_container_width=True)

    # Flow insights
    st.markdown("**Recent Insights:**")
    st.markdown("• Strong flow achieved during coding sessions")
    st.markdown("• Interruptions remain primary blocker")
    st.markdown("• Morning sessions show highest scores")


def show_integral_overview(api_client):
    """Show Integral development overview"""

    # Mock integral radar data
    dimensions = ['Wake Up', 'Grow Up', 'Clean Up', 'Open Up', 'Show Up']
    scores = [7.2, 8.1, 6.8, 7.5, 8.3]

    fig = go.Figure()

    fig.add_trace(go.Scatterpolar(
        r=scores,
        theta=dimensions,
        fill='toself',
        name='Current Level',
        line_color='#ff7f0e',
        fillcolor='rgba(255, 127, 14, 0.2)'
    ))

    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 10]
            )),
        showlegend=False,
        height=300,
        margin=dict(l=20, r=20, t=40, b=20)
    )

    st.plotly_chart(fig, use_container_width=True)

    # Development focus
    st.markdown("**Development Focus:**")
    st.markdown("• **Growth Edge:** Clean Up (shadow work)")
    st.markdown("• **Strength:** Show Up (service)")
    st.markdown("• **Overall Stage:** Established")


def show_grit_overview(api_client):
    """Show GRIT assessment overview"""

    # Mock GRIT data
    grit_components = ['Consistency', 'Perseverance', 'Passion', 'Resilience']
    scores = [6.2, 6.8, 5.9, 6.4]

    fig = px.bar(
        x=grit_components,
        y=scores,
        title="GRIT Dimensions",
        color=scores,
        color_continuous_scale="Viridis",
        range_color=[0, 7]
    )

    fig.update_layout(
        height=300,
        margin=dict(l=20, r=20, t=40, b=20),
        showlegend=False
    )

    fig.update_xaxis(title="")
    fig.update_yaxis(title="Score (0-7)", range=[0, 7])

    st.plotly_chart(fig, use_container_width=True)

    # Current challenge
    st.markdown("**Current Challenge:**")
    st.markdown("*Building the OMEGA platform coaching system*")
    st.progress(0.65)
    st.caption("Progress: 65% • Duration: 14 days")


def show_coaching_overview(api_client):
    """Show coaching sessions overview"""

    # Mock coaching data
    session_types = ['Integrated', 'Flow', 'GRIT', 'Integral']
    session_counts = [5, 3, 2, 1]

    fig = px.pie(
        values=session_counts,
        names=session_types,
        title="Session Types (Last 30 Days)",
        color_discrete_sequence=px.colors.qualitative.Set3
    )

    fig.update_layout(
        height=250,
        margin=dict(l=20, r=20, t=40, b=20),
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=-0.2)
    )

    st.plotly_chart(fig, use_container_width=True)

    # Session stats
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Total Sessions", "11", "3")
    with col2:
        st.metric("Avg. Effectiveness", "4.2/5", "0.2")

    # Last session
    st.markdown("**Last Session:**")
    st.markdown("• *Integrated Coaching* - 2 hours ago")
    st.markdown("• Duration: 35 minutes")
    st.markdown("• Rating: ⭐⭐⭐⭐⭐")