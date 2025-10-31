"""
Pydantic models for API request/response validation.
"""
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field, ConfigDict


class ChatMessageRequest(BaseModel):
    """Request model for sending a chat message."""
    user_id: str = Field(..., description="Unique identifier for the user")
    session_id: str = Field(..., description="Session identifier for conversation continuity")
    message: str = Field(..., min_length=1, description="User's message to the counselor")

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "user_id": "user_123",
                "session_id": "session_456",
                "message": "오늘 회사에서 힘든 일이 있었어요."
            }
        }
    )


class ChatMessageResponse(BaseModel):
    """Response model for chat message."""
    user_id: str
    session_id: str
    user_message: str
    assistant_message: str
    timestamp: datetime
    context_used: int = Field(description="Number of past conversations used as context")

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "user_id": "user_123",
                "session_id": "session_456",
                "user_message": "오늘 회사에서 힘든 일이 있었어요.",
                "assistant_message": "회사에서 힘든 일을 겪으셨군요. 어떤 일이 있었는지 자세히 말씀해 주실 수 있나요?",
                "timestamp": "2024-01-01T12:00:00Z",
                "context_used": 3
            }
        }
    )


class HistoryMessage(BaseModel):
    """Single message in conversation history."""
    role: str = Field(..., description="Message role: 'user' or 'assistant'")
    content: str = Field(..., description="Message content")
    timestamp: datetime = Field(..., description="When the message was sent")

    model_config = ConfigDict(from_attributes=True)


class ConversationHistoryResponse(BaseModel):
    """Response model for conversation history."""
    user_id: str
    session_id: Optional[str] = None
    messages: List[HistoryMessage]
    total_count: int

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "user_id": "user_123",
                "session_id": "session_456",
                "messages": [
                    {
                        "role": "user",
                        "content": "오늘 회사에서 힘든 일이 있었어요.",
                        "timestamp": "2024-01-01T12:00:00Z"
                    },
                    {
                        "role": "assistant",
                        "content": "회사에서 힘든 일을 겪으셨군요. 어떤 일이 있었는지 자세히 말씀해 주실 수 있나요?",
                        "timestamp": "2024-01-01T12:00:05Z"
                    }
                ],
                "total_count": 2
            }
        }
    )


class ErrorResponse(BaseModel):
    """Error response model."""
    error: str
    detail: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "error": "Internal Server Error",
                "detail": "Failed to generate response",
                "timestamp": "2024-01-01T12:00:00Z"
            }
        }
    )
