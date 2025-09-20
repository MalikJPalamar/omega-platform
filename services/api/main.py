#!/usr/bin/env python3
"""
OMEGA Platform API Gateway
Main FastAPI application entry point
"""

import logging
import sys
from contextlib import asynccontextmanager
from typing import Dict, Any

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
import structlog

from core.config import Settings
from core.database import Database
from core.monitoring import setup_metrics
from api.routes import health, assess, chat, mcp
from api.middleware import LoggingMiddleware, RateLimitingMiddleware

# Configure structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger()

# Global settings
settings = Settings()

# Metrics
REQUEST_COUNT = Counter('omega_requests_total', 'Total requests', ['method', 'endpoint', 'status'])
REQUEST_DURATION = Histogram('omega_request_duration_seconds', 'Request duration')


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan context manager"""
    # Startup
    logger.info("Starting OMEGA Platform API", version="0.1.0")

    try:
        # Initialize database connection
        await Database.initialize()
        logger.info("Database connection established")

        # Initialize monitoring
        setup_metrics()
        logger.info("Monitoring initialized")

        yield

    except Exception as e:
        logger.error("Failed to initialize application", error=str(e))
        sys.exit(1)

    finally:
        # Shutdown
        logger.info("Shutting down OMEGA Platform API")
        await Database.close()


# Create FastAPI application
app = FastAPI(
    title="OMEGA Platform API",
    description="Exponential Human-Development Engine API",
    version="0.1.0",
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None,
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if settings.debug else settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Custom middleware
app.add_middleware(LoggingMiddleware)
app.add_middleware(RateLimitingMiddleware)


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Global HTTP exception handler"""
    logger.warning(
        "HTTP exception occurred",
        path=request.url.path,
        method=request.method,
        status_code=exc.status_code,
        detail=exc.detail
    )
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.detail, "status_code": exc.status_code}
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Global general exception handler"""
    logger.error(
        "Unexpected error occurred",
        path=request.url.path,
        method=request.method,
        error=str(exc),
        exc_info=True
    )
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error", "status_code": 500}
    )


@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    """Middleware to collect metrics"""
    with REQUEST_DURATION.time():
        response = await call_next(request)

    REQUEST_COUNT.labels(
        method=request.method,
        endpoint=request.url.path,
        status=response.status_code
    ).inc()

    return response


# Include API routes
app.include_router(health.router, prefix="/api/v1")
try:
    from app.routers.assessment import router as assessment_router
    app.include_router(assessment_router)
    logger.info("Assessment router loaded successfully")
except ImportError as e:
    logger.warning("Assessment router not available", error=str(e))

try:
    from app.routers.coaching import router as coaching_router
    app.include_router(coaching_router)
    logger.info("Coaching router loaded successfully")
except ImportError as e:
    logger.warning("Coaching router not available", error=str(e))

try:
    app.include_router(assess.router, prefix="/api/v1")
except ImportError:
    logger.warning("Legacy assess router not available")

try:
    app.include_router(chat.router, prefix="/api/v1")
except ImportError:
    logger.warning("Chat router not available")

try:
    app.include_router(mcp.router, prefix="/api/v1")
except ImportError:
    logger.warning("MCP router not available")


@app.get("/metrics")
async def metrics():
    """Prometheus metrics endpoint"""
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": "OMEGA Platform API",
        "version": "0.1.0",
        "status": "operational",
        "framework_integration": ["Flow Science", "Integral Theory", "GRIT Methodology"],
        "docs": "/docs" if settings.debug else "disabled"
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
        log_level=settings.log_level.lower()
    )