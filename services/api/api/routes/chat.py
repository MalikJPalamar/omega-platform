#!/usr/bin/env python3
"""
Chat Routes
AI coaching conversation endpoints
"""

from fastapi import APIRouter
import structlog

logger = structlog.get_logger()

router = APIRouter(tags=["chat"])


@router.post("/chat")
async def coaching_chat():
    """Coaching conversation endpoint (placeholder)"""
    return {"message": "Coaching chat endpoint - coming soon"}


@router.get("/chat/history")
async def chat_history():
    """Chat history endpoint (placeholder)"""
    return {"message": "Chat history endpoint - coming soon"}