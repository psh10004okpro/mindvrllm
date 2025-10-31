"""
Chat router for psychological counseling endpoints.
"""
import logging
import os
from datetime import datetime
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import (
    ChatMessageRequest,
    ChatMessageResponse,
    ConversationHistoryResponse,
    HistoryMessage,
    ErrorResponse
)
from app.services.memory_service import MemoryService
from app.services.openai_service import OpenAIService
from app.services.crisis_detector import SeverityLevel

# Configure logging
logger = logging.getLogger(__name__)

# Create router
router = APIRouter(prefix="/api", tags=["chat"])

# Get configuration
MAX_CONTEXT_MESSAGES = int(os.getenv("MAX_CONTEXT_MESSAGES", "10"))


@router.post(
    "/chat",
    response_model=ChatMessageResponse,
    responses={
        500: {"model": ErrorResponse, "description": "Internal server error"}
    }
)
async def chat(
    request: ChatMessageRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Send a message to the psychological counselor AI.

    - **user_id**: Unique identifier for the user
    - **session_id**: Session identifier for conversation continuity
    - **message**: User's message to the counselor

    Returns the AI counselor's response along with metadata.
    """
    try:
        logger.info(f"Received chat request from user {request.user_id}")

        # Initialize services
        memory_service = MemoryService(db)
        openai_service = OpenAIService()

        # Advanced crisis detection with severity assessment
        crisis_result = openai_service.detect_crisis(request.message)

        if crisis_result.is_crisis:
            logger.warning(
                f"Crisis detected for user {request.user_id} - "
                f"Severity: {crisis_result.severity.name}, "
                f"Types: {[t.value for t in crisis_result.crisis_types]}, "
                f"Confidence: {crisis_result.confidence:.2f}"
            )

            # Generate severity-appropriate response
            assistant_message = openai_service.generate_crisis_response(crisis_result.severity)

            # Save messages with crisis metadata
            await memory_service.save_message(
                user_id=request.user_id,
                session_id=request.session_id,
                role="user",
                content=request.message
            )
            await memory_service.save_message(
                user_id=request.user_id,
                session_id=request.session_id,
                role="assistant",
                content=assistant_message
            )
            await db.commit()

            logger.info(
                f"Crisis response sent - Severity: {crisis_result.severity.name}, "
                f"Matched patterns: {len(crisis_result.matched_patterns)}"
            )

            return ChatMessageResponse(
                user_id=request.user_id,
                session_id=request.session_id,
                user_message=request.message,
                assistant_message=assistant_message,
                timestamp=datetime.utcnow(),
                context_used=0
            )

        # Get relevant context from past conversations
        retrieved_context = await memory_service.get_relevant_context(
            user_id=request.user_id,
            query=request.message,
            top_k=5,
            exclude_session=request.session_id
        )

        # Get recent messages from current session
        recent_messages = await memory_service.get_recent_messages(
            user_id=request.user_id,
            session_id=request.session_id,
            limit=MAX_CONTEXT_MESSAGES
        )

        # Generate AI response
        assistant_message = await openai_service.generate_counseling_response(
            user_message=request.message,
            recent_messages=recent_messages,
            retrieved_context=retrieved_context
        )

        # Save both messages to database
        await memory_service.save_message(
            user_id=request.user_id,
            session_id=request.session_id,
            role="user",
            content=request.message
        )
        await memory_service.save_message(
            user_id=request.user_id,
            session_id=request.session_id,
            role="assistant",
            content=assistant_message
        )

        await db.commit()

        logger.info(f"Successfully processed chat for user {request.user_id}")

        return ChatMessageResponse(
            user_id=request.user_id,
            session_id=request.session_id,
            user_message=request.message,
            assistant_message=assistant_message,
            timestamp=datetime.utcnow(),
            context_used=len(retrieved_context)
        )

    except Exception as e:
        logger.error(f"Error processing chat request: {e}", exc_info=True)
        await db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process chat request: {str(e)}"
        )


@router.get(
    "/history/{user_id}",
    response_model=ConversationHistoryResponse,
    responses={
        500: {"model": ErrorResponse, "description": "Internal server error"}
    }
)
async def get_history(
    user_id: str,
    session_id: str = None,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """
    Get conversation history for a user.

    - **user_id**: Unique identifier for the user
    - **session_id**: (Optional) Filter by specific session
    - **limit**: Maximum number of messages to retrieve (default: 100)

    Returns the conversation history in chronological order.
    """
    try:
        logger.info(f"Retrieving history for user {user_id}")

        memory_service = MemoryService(db)

        # Get conversation history
        messages = await memory_service.get_conversation_history(
            user_id=user_id,
            session_id=session_id,
            limit=limit
        )

        # Convert to response format (reverse to chronological order)
        history_messages = [
            HistoryMessage(
                role=msg.role,
                content=msg.content,
                timestamp=msg.timestamp
            )
            for msg in reversed(messages)
        ]

        logger.info(f"Retrieved {len(history_messages)} messages for user {user_id}")

        return ConversationHistoryResponse(
            user_id=user_id,
            session_id=session_id,
            messages=history_messages,
            total_count=len(history_messages)
        )

    except Exception as e:
        logger.error(f"Error retrieving history: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve conversation history: {str(e)}"
        )


@router.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "timestamp": datetime.utcnow()}
