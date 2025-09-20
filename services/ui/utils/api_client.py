"""
OMEGA API Client
HTTP client for communicating with the OMEGA Platform API
"""

import httpx
import streamlit as st
from typing import Dict, List, Optional, Any
import json


class OmegaAPIClient:
    """Client for OMEGA Platform API"""

    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip('/')
        self.client = httpx.Client(timeout=30.0)

    def _make_request(self, method: str, endpoint: str, **kwargs) -> Optional[Dict]:
        """Make HTTP request to API"""
        url = f"{self.base_url}{endpoint}"

        try:
            response = self.client.request(method, url, **kwargs)
            response.raise_for_status()
            return response.json()

        except httpx.HTTPStatusError as e:
            st.error(f"API Error {e.response.status_code}: {e.response.text}")
            return None
        except httpx.RequestError as e:
            st.error(f"Request Error: {str(e)}")
            return None
        except Exception as e:
            st.error(f"Unexpected Error: {str(e)}")
            return None

    # Assessment methods
    def create_flow_assessment(self, data: Dict) -> Optional[Dict]:
        """Create a Flow daily assessment"""
        return self._make_request("POST", "/api/v1/assessment/flow/daily", json=data)

    def create_integral_assessment(self, data: Dict) -> Optional[Dict]:
        """Create an Integral radar assessment"""
        return self._make_request("POST", "/api/v1/assessment/integral/radar", json=data)

    def create_grit_assessment(self, data: Dict) -> Optional[Dict]:
        """Create a GRIT assessment"""
        return self._make_request("POST", "/api/v1/assessment/grit", json=data)

    def get_assessment_history(self, params: Optional[Dict] = None) -> Optional[List]:
        """Get assessment history"""
        return self._make_request("GET", "/api/v1/assessment/history", params=params)

    def get_assessment_dashboard(self) -> Optional[Dict]:
        """Get assessment dashboard data"""
        return self._make_request("GET", "/api/v1/assessment/dashboard")

    def get_assessment_insights(self, assessment_id: str) -> Optional[Dict]:
        """Get insights for a specific assessment"""
        return self._make_request("GET", f"/api/v1/assessment/insights/{assessment_id}")

    # Coaching methods
    def get_conversation_types(self) -> Optional[Dict]:
        """Get available conversation types"""
        return self._make_request("GET", "/api/v1/coaching/conversation-types")

    def start_conversation(self, data: Dict) -> Optional[Dict]:
        """Start a new coaching conversation"""
        return self._make_request("POST", "/api/v1/coaching/conversations/start", json=data)

    def continue_conversation(self, session_id: str, message: str) -> Optional[Dict]:
        """Continue a coaching conversation"""
        data = {"message": message}
        return self._make_request("POST", f"/api/v1/coaching/conversations/{session_id}/continue", json=data)

    def end_conversation(self, session_id: str, rating: Optional[int] = None) -> Optional[Dict]:
        """End a coaching conversation"""
        data = {"session_rating": rating} if rating else {}
        return self._make_request("POST", f"/api/v1/coaching/conversations/{session_id}/end", json=data)

    def get_conversation(self, session_id: str) -> Optional[Dict]:
        """Get a specific conversation"""
        return self._make_request("GET", f"/api/v1/coaching/conversations/{session_id}")

    def get_conversations(self, params: Optional[Dict] = None) -> Optional[List]:
        """Get coaching conversations"""
        return self._make_request("GET", "/api/v1/coaching/conversations", params=params)

    def get_coaching_dashboard(self) -> Optional[Dict]:
        """Get coaching dashboard data"""
        return self._make_request("GET", "/api/v1/coaching/dashboard")

    def get_coaching_history(self, params: Optional[Dict] = None) -> Optional[Dict]:
        """Get coaching history and analytics"""
        return self._make_request("GET", "/api/v1/coaching/history", params=params)

    # Health check
    def health_check(self) -> Optional[Dict]:
        """Check API health"""
        return self._make_request("GET", "/api/v1/health")

    def close(self):
        """Close the HTTP client"""
        self.client.close()


@st.cache_data(ttl=300)  # Cache for 5 minutes
def get_cached_conversation_types(api_url: str) -> Dict:
    """Get conversation types with caching"""
    client = OmegaAPIClient(api_url)
    result = client.get_conversation_types()
    client.close()
    return result or {"conversation_types": {}}


@st.cache_data(ttl=60)  # Cache for 1 minute
def get_cached_api_health(api_url: str) -> Dict:
    """Get API health with caching"""
    client = OmegaAPIClient(api_url)
    result = client.health_check()
    client.close()
    return result or {"status": "unknown"}