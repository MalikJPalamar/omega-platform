"""
OMEGA Platform UI
Streamlit Dashboard for Assessment and Coaching
"""

import streamlit as st
from streamlit_option_menu import option_menu
import os

# Configure page
st.set_page_config(
    page_title="OMEGA Platform",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Import pages
from pages import dashboard, assessments, coaching, analytics

# Configuration
API_URL = os.getenv("API_URL", "http://omega-api:8000")

def main():
    """Main application entry point"""

    # Custom CSS for better styling
    st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
        background: linear-gradient(90deg, #1f77b4, #ff7f0e);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    .metric-card {
        background: white;
        padding: 1rem;
        border-radius: 0.5rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        border-left: 4px solid #1f77b4;
    }

    .assessment-card {
        background: #f8f9fa;
        padding: 1.5rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
        border: 1px solid #e9ecef;
    }

    .coaching-card {
        background: #fff3cd;
        padding: 1.5rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
        border: 1px solid #ffeaa7;
    }

    .sidebar .block-container {
        padding-top: 2rem;
    }
    </style>
    """, unsafe_allow_html=True)

    # Main header
    st.markdown('<div class="main-header">🧠 OMEGA Platform</div>', unsafe_allow_html=True)
    st.markdown('<p style="text-align: center; color: #666; font-size: 1.2rem;">Exponential Human Development Engine</p>', unsafe_allow_html=True)

    # Sidebar navigation
    with st.sidebar:
        st.image("https://via.placeholder.com/200x80/1f77b4/ffffff?text=OMEGA", use_column_width=True)

        selected = option_menu(
            menu_title="Navigation",
            options=["Dashboard", "Assessments", "Coaching", "Analytics"],
            icons=["speedometer2", "clipboard-check", "chat-dots", "graph-up"],
            menu_icon="list",
            default_index=0,
            styles={
                "container": {"padding": "0!important", "background-color": "#fafafa"},
                "icon": {"color": "#1f77b4", "font-size": "18px"},
                "nav-link": {
                    "font-size": "16px",
                    "text-align": "left",
                    "margin": "0px",
                    "--hover-color": "#eee",
                },
                "nav-link-selected": {"background-color": "#1f77b4"},
            },
        )

        # User info section
        st.markdown("---")
        st.markdown("### User Profile")
        st.markdown("**Name:** Demo User")
        st.markdown("**Plan:** Development")
        st.markdown("**Joined:** September 2025")

        # Quick stats
        st.markdown("### Quick Stats")
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Assessments", "12", "2")
        with col2:
            st.metric("Sessions", "8", "1")

    # Route to selected page
    if selected == "Dashboard":
        dashboard.show_dashboard(API_URL)
    elif selected == "Assessments":
        assessments.show_assessments(API_URL)
    elif selected == "Coaching":
        coaching.show_coaching(API_URL)
    elif selected == "Analytics":
        analytics.show_analytics(API_URL)

    # Footer
    st.markdown("---")
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown(
            '<p style="text-align: center; color: #666; font-size: 0.9rem;">'
            'OMEGA Platform • Integrating Flow Science, Integral Theory & GRIT Methodology'
            '</p>',
            unsafe_allow_html=True
        )

if __name__ == "__main__":
    main()