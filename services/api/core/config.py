#!/usr/bin/env python3
"""
OMEGA Platform Configuration
Centralized configuration management using Pydantic Settings
"""

from typing import List, Optional
from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings with environment variable support"""

    # ========================================================================
    # APPLICATION SETTINGS
    # ========================================================================
    environment: str = Field(default="development", description="Environment name")
    debug: bool = Field(default=True, description="Debug mode")
    log_level: str = Field(default="INFO", description="Logging level")
    allowed_origins: List[str] = Field(
        default=["http://localhost:8501", "http://localhost:3000"],
        description="CORS allowed origins"
    )

    # ========================================================================
    # LLM CONFIGURATION (OpenRouter/Kimi K2)
    # ========================================================================
    llm_provider: str = Field(default="openrouter", description="LLM provider")
    openrouter_api_key: str = Field(..., description="OpenRouter API key")
    openrouter_base_url: str = Field(
        default="https://openrouter.ai/api/v1",
        description="OpenRouter base URL"
    )
    openrouter_model: str = Field(
        default="moonshotai/kimi-k2",
        description="OpenRouter model name"
    )

    # ========================================================================
    # DATABASE CONFIGURATION
    # ========================================================================
    supabase_url: str = Field(..., description="Supabase project URL")
    supabase_service_role: str = Field(..., description="Supabase service role key")
    supabase_anon_key: Optional[str] = Field(None, description="Supabase anonymous key")

    # ========================================================================
    # MESSAGE BUS CONFIGURATION
    # ========================================================================
    nats_url: str = Field(
        default="nats://nats:4222",
        description="NATS server URL"
    )
    nats_max_reconnect_attempts: int = Field(
        default=10,
        description="Maximum NATS reconnection attempts"
    )

    # ========================================================================
    # VECTOR DATABASE CONFIGURATION
    # ========================================================================
    vectordb_url: str = Field(
        default="http://chroma:8000",
        description="ChromaDB server URL"
    )
    chroma_auth_token: str = Field(
        default="omega-dev-token",
        description="ChromaDB authentication token"
    )

    # ========================================================================
    # SECURITY SETTINGS
    # ========================================================================
    jwt_secret_key: str = Field(
        default="omega-dev-secret-change-in-production",
        description="JWT signing secret"
    )
    jwt_algorithm: str = Field(default="HS256", description="JWT algorithm")
    jwt_expiration_hours: int = Field(default=24, description="JWT expiration time")

    encryption_key: str = Field(
        default="omega-encryption-key-change-in-production",
        description="Data encryption key"
    )

    # ========================================================================
    # RATE LIMITING
    # ========================================================================
    rate_limit_requests: int = Field(
        default=100,
        description="Requests per minute per IP"
    )
    rate_limit_window: int = Field(
        default=60,
        description="Rate limit window in seconds"
    )

    # ========================================================================
    # ASSESSMENT CONFIGURATION
    # ========================================================================
    flow_assessment_retention_days: int = Field(
        default=7,
        description="Flow assessment data retention (days)"
    )
    integral_assessment_retention_days: int = Field(
        default=30,
        description="Integral assessment data retention (days)"
    )
    grit_assessment_retention_days: int = Field(
        default=30,
        description="GRIT assessment data retention (days)"
    )

    # ========================================================================
    # COACHING CONFIGURATION
    # ========================================================================
    max_conversation_length: int = Field(
        default=50,
        description="Maximum conversation turns"
    )
    conversation_timeout_minutes: int = Field(
        default=30,
        description="Conversation timeout"
    )
    max_tokens_per_request: int = Field(
        default=1000,
        description="Maximum tokens per LLM request"
    )

    # ========================================================================
    # MONITORING AND ALERTING
    # ========================================================================
    sentry_dsn: Optional[str] = Field(None, description="Sentry DSN for error tracking")
    slack_webhook: Optional[str] = Field(None, description="Slack webhook for alerts")
    monitoring_email: Optional[str] = Field(None, description="Monitoring email")

    # ========================================================================
    # PERFORMANCE SETTINGS
    # ========================================================================
    response_cache_ttl: int = Field(
        default=300,
        description="Response cache TTL in seconds"
    )
    vector_search_limit: int = Field(
        default=10,
        description="Maximum vector search results"
    )
    analytics_batch_size: int = Field(
        default=100,
        description="Analytics processing batch size"
    )

    class Config:
        """Pydantic configuration"""
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        extra = "ignore"

    def get_database_url(self) -> str:
        """Get the database connection URL"""
        return f"postgresql://postgres:[PASSWORD]@{self.supabase_url.replace('https://', '').replace('http://', '')}:5432/postgres"

    def get_llm_config(self) -> dict:
        """Get LLM configuration dictionary"""
        return {
            "provider": self.llm_provider,
            "api_key": self.openrouter_api_key,
            "base_url": self.openrouter_base_url,
            "model": self.openrouter_model,
            "max_tokens": self.max_tokens_per_request,
        }

    def get_vector_config(self) -> dict:
        """Get vector database configuration"""
        return {
            "url": self.vectordb_url,
            "auth_token": self.chroma_auth_token,
            "search_limit": self.vector_search_limit,
        }

    def is_production(self) -> bool:
        """Check if running in production environment"""
        return self.environment.lower() == "production"

    def is_development(self) -> bool:
        """Check if running in development environment"""
        return self.environment.lower() == "development"


# Global settings instance
settings = Settings()