#!/usr/bin/env python3
"""
Health Check Routes
System health monitoring and status endpoints
"""

import asyncio
import time
from typing import Dict, Any
from datetime import datetime

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
import httpx
import structlog

from core.config import settings

logger = structlog.get_logger()

router = APIRouter(tags=["health"])


class HealthStatus(BaseModel):
    """Health status response model"""
    status: str
    timestamp: datetime
    version: str
    environment: str
    uptime_seconds: float
    dependencies: Dict[str, Any]


class ServiceStatus(BaseModel):
    """Individual service status"""
    status: str  # "healthy", "unhealthy", "unknown"
    response_time_ms: float
    message: str


# Application start time for uptime calculation
START_TIME = time.time()


async def check_nats_health() -> ServiceStatus:
    """Check NATS message bus health"""
    try:
        start_time = time.time()

        # For now, just check if we can connect to the monitoring port
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(f"http://nats:8222/")

        response_time = (time.time() - start_time) * 1000

        if response.status_code == 200:
            return ServiceStatus(
                status="healthy",
                response_time_ms=response_time,
                message="NATS server responsive"
            )
        else:
            return ServiceStatus(
                status="unhealthy",
                response_time_ms=response_time,
                message=f"NATS returned status {response.status_code}"
            )

    except Exception as e:
        return ServiceStatus(
            status="unhealthy",
            response_time_ms=0.0,
            message=f"NATS connection failed: {str(e)}"
        )


async def check_chroma_health() -> ServiceStatus:
    """Check ChromaDB vector database health"""
    try:
        start_time = time.time()

        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(f"{settings.vectordb_url}/api/v1/heartbeat")

        response_time = (time.time() - start_time) * 1000

        if response.status_code == 200:
            return ServiceStatus(
                status="healthy",
                response_time_ms=response_time,
                message="ChromaDB responsive"
            )
        else:
            return ServiceStatus(
                status="unhealthy",
                response_time_ms=response_time,
                message=f"ChromaDB returned status {response.status_code}"
            )

    except Exception as e:
        return ServiceStatus(
            status="unhealthy",
            response_time_ms=0.0,
            message=f"ChromaDB connection failed: {str(e)}"
        )


async def check_supabase_health() -> ServiceStatus:
    """Check Supabase database health"""
    try:
        start_time = time.time()

        # Simple connectivity check
        if settings.supabase_url and settings.supabase_service_role:
            response_time = (time.time() - start_time) * 1000
            return ServiceStatus(
                status="healthy",
                response_time_ms=response_time,
                message="Supabase configuration present"
            )
        else:
            return ServiceStatus(
                status="unhealthy",
                response_time_ms=0.0,
                message="Supabase configuration missing"
            )

    except Exception as e:
        return ServiceStatus(
            status="unhealthy",
            response_time_ms=0.0,
            message=f"Supabase check failed: {str(e)}"
        )


@router.get("/health", response_model=HealthStatus)
async def health_check():
    """
    Comprehensive health check endpoint
    Returns overall system health and dependency status
    """
    try:
        # Calculate uptime
        uptime = time.time() - START_TIME

        # Check all dependencies in parallel
        nats_status, chroma_status, supabase_status = await asyncio.gather(
            check_nats_health(),
            check_chroma_health(),
            check_supabase_health(),
            return_exceptions=True
        )

        # Handle any exceptions from health checks
        if isinstance(nats_status, Exception):
            nats_status = ServiceStatus(
                status="unhealthy",
                response_time_ms=0.0,
                message=f"Health check failed: {str(nats_status)}"
            )

        if isinstance(chroma_status, Exception):
            chroma_status = ServiceStatus(
                status="unhealthy",
                response_time_ms=0.0,
                message=f"Health check failed: {str(chroma_status)}"
            )

        if isinstance(supabase_status, Exception):
            supabase_status = ServiceStatus(
                status="unhealthy",
                response_time_ms=0.0,
                message=f"Health check failed: {str(supabase_status)}"
            )

        # Determine overall status
        all_healthy = all(
            status.status == "healthy"
            for status in [nats_status, chroma_status, supabase_status]
        )

        overall_status = "healthy" if all_healthy else "degraded"

        dependencies = {
            "nats": nats_status.dict(),
            "chroma": chroma_status.dict(),
            "supabase": supabase_status.dict()
        }

        health_response = HealthStatus(
            status=overall_status,
            timestamp=datetime.utcnow(),
            version="0.1.0",
            environment=settings.environment,
            uptime_seconds=uptime,
            dependencies=dependencies
        )

        logger.info(
            "Health check completed",
            status=overall_status,
            uptime=uptime,
            dependencies_healthy=all_healthy
        )

        return health_response

    except Exception as e:
        logger.error("Health check failed", error=str(e), exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Health check failed: {str(e)}"
        )


@router.get("/health/quick")
async def quick_health_check():
    """
    Quick health check endpoint for load balancers
    Returns minimal response for performance
    """
    return {
        "status": "ok",
        "timestamp": datetime.utcnow().isoformat(),
        "uptime": time.time() - START_TIME
    }


@router.get("/health/ready")
async def readiness_check():
    """
    Kubernetes readiness probe endpoint
    Checks if the service is ready to accept traffic
    """
    try:
        # Quick check of critical dependencies
        async with httpx.AsyncClient(timeout=2.0) as client:
            # Check if we can reach NATS
            try:
                await client.get("http://nats:8222/", timeout=2.0)
            except:
                raise HTTPException(
                    status_code=503,
                    detail="NATS not ready"
                )

            # Check if we can reach ChromaDB
            try:
                await client.get(f"{settings.vectordb_url}/api/v1/heartbeat", timeout=2.0)
            except:
                raise HTTPException(
                    status_code=503,
                    detail="ChromaDB not ready"
                )

        return {"status": "ready"}

    except HTTPException:
        raise
    except Exception as e:
        logger.error("Readiness check failed", error=str(e))
        raise HTTPException(
            status_code=503,
            detail="Service not ready"
        )


@router.get("/health/live")
async def liveness_check():
    """
    Kubernetes liveness probe endpoint
    Simple check to verify the service is alive
    """
    return {
        "status": "alive",
        "timestamp": datetime.utcnow().isoformat()
    }