"""
OMEGA Metric Cards Component
Reusable metric display components
"""

import streamlit as st
import plotly.graph_objects as go
from typing import List, Dict, Any


def show_metric_cards(metrics: List[Dict[str, Any]]):
    """Display a row of metric cards"""

    cols = st.columns(len(metrics))

    for i, metric in enumerate(metrics):
        with cols[i]:
            st.markdown(f"""
            <div class="metric-card">
                <h3 style="margin: 0; color: #1f77b4;">{metric.get('title', 'Metric')}</h3>
                <h1 style="margin: 0.2rem 0; color: #333;">{metric.get('value', 'N/A')}</h1>
                <p style="margin: 0; color: #666; font-size: 0.9rem;">{metric.get('subtitle', '')}</p>
            </div>
            """, unsafe_allow_html=True)


def show_gauge_chart(value: float, title: str, max_value: float = 10, color: str = "#1f77b4"):
    """Show a gauge chart for a metric"""

    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': title},
        gauge={
            'axis': {'range': [None, max_value]},
            'bar': {'color': color},
            'steps': [
                {'range': [0, max_value * 0.4], 'color': "lightgray"},
                {'range': [max_value * 0.4, max_value * 0.7], 'color': "yellow"},
                {'range': [max_value * 0.7, max_value], 'color': "lightgreen"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': max_value * 0.9
            }
        }
    ))

    fig.update_layout(height=250, margin=dict(l=20, r=20, t=40, b=20))
    return fig


def show_progress_bar(value: float, max_value: float = 1.0, label: str = "", color: str = "#1f77b4"):
    """Show a progress bar with label"""

    progress = value / max_value if max_value > 0 else 0
    percentage = int(progress * 100)

    st.markdown(f"""
    <div style="margin: 1rem 0;">
        <div style="display: flex; justify-content: space-between; margin-bottom: 0.25rem;">
            <span style="font-weight: bold;">{label}</span>
            <span>{percentage}%</span>
        </div>
        <div style="width: 100%; background-color: #e0e0e0; border-radius: 0.25rem; height: 0.75rem;">
            <div style="background-color: {color}; height: 100%; border-radius: 0.25rem; width: {percentage}%;"></div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def show_status_badge(status: str, color_map: Dict[str, str] = None):
    """Show a status badge"""

    default_colors = {
        "active": "#28a745",
        "completed": "#17a2b8",
        "pending": "#ffc107",
        "error": "#dc3545",
        "healthy": "#28a745",
        "unhealthy": "#dc3545",
        "degraded": "#ffc107"
    }

    colors = color_map or default_colors
    color = colors.get(status.lower(), "#6c757d")

    st.markdown(f"""
    <span style="
        background-color: {color};
        color: white;
        padding: 0.25rem 0.5rem;
        border-radius: 0.25rem;
        font-size: 0.8rem;
        font-weight: bold;
        text-transform: uppercase;
    ">{status}</span>
    """, unsafe_allow_html=True)


def show_insight_card(insight: Dict[str, Any]):
    """Show an insight card with confidence score"""

    confidence = insight.get('confidence_score', 0.5)
    confidence_color = "#28a745" if confidence > 0.8 else "#ffc107" if confidence > 0.5 else "#dc3545"

    st.markdown(f"""
    <div style="
        background: #f8f9fa;
        border-left: 4px solid #17a2b8;
        padding: 1rem;
        margin: 0.5rem 0;
        border-radius: 0.25rem;
    ">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.5rem;">
            <h4 style="margin: 0; color: #17a2b8;">{insight.get('title', 'Insight')}</h4>
            <span style="
                background-color: {confidence_color};
                color: white;
                padding: 0.125rem 0.375rem;
                border-radius: 0.125rem;
                font-size: 0.7rem;
                font-weight: bold;
            ">{int(confidence * 100)}% confident</span>
        </div>
        <p style="margin: 0.5rem 0; color: #333;">{insight.get('description', '')}</p>
    </div>
    """, unsafe_allow_html=True)

    # Show recommendations if available
    recommendations = insight.get('actionable_recommendations', [])
    if recommendations:
        st.markdown("**Recommended Actions:**")
        for i, rec in enumerate(recommendations[:3], 1):  # Show top 3
            st.markdown(f"{i}. {rec}")


def show_trend_indicator(current: float, previous: float, format_func=None):
    """Show a trend indicator with arrow and color"""

    if format_func is None:
        format_func = lambda x: f"{x:.1f}"

    diff = current - previous
    percentage_change = (diff / previous * 100) if previous != 0 else 0

    if diff > 0:
        arrow = "↗️"
        color = "#28a745"
        sign = "+"
    elif diff < 0:
        arrow = "↘️"
        color = "#dc3545"
        sign = ""
    else:
        arrow = "➡️"
        color = "#6c757d"
        sign = ""

    st.markdown(f"""
    <div style="display: flex; align-items: center; gap: 0.5rem;">
        <span style="font-size: 1.2rem;">{arrow}</span>
        <span style="color: {color}; font-weight: bold;">
            {sign}{format_func(diff)} ({sign}{percentage_change:.1f}%)
        </span>
    </div>
    """, unsafe_allow_html=True)