#!/usr/bin/env python3
"""
Rate Limiting Middleware
Basic rate limiting implementation
"""

import time
from typing import Callable
from collections import defaultdict
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response, JSONResponse
import structlog

from core.config import settings

logger = structlog.get_logger()


class RateLimitingMiddleware(BaseHTTPMiddleware):
    """Basic rate limiting middleware"""

    def __init__(self, app):
        super().__init__(app)
        self.requests = defaultdict(list)

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # Get client IP
        client_ip = request.client.host if request.client else "unknown"

        # Current time
        now = time.time()

        # Clean old requests
        cutoff = now - settings.rate_limit_window
        self.requests[client_ip] = [
            req_time for req_time in self.requests[client_ip]
            if req_time > cutoff
        ]

        # Check rate limit
        if len(self.requests[client_ip]) >= settings.rate_limit_requests:
            logger.warning(
                "Rate limit exceeded",
                client_ip=client_ip,
                requests_count=len(self.requests[client_ip])
            )
            return JSONResponse(
                status_code=429,
                content={
                    "error": "Rate limit exceeded",
                    "retry_after": settings.rate_limit_window
                }
            )

        # Add current request
        self.requests[client_ip].append(now)

        # Process request
        response = await call_next(request)
        return response