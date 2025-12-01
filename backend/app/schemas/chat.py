"""Chat schemas for AI-assisted fraud analysis."""

from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List


class ChatRequest(BaseModel):
    """Schema for chat request."""
    message: str = Field(..., min_length=1, max_length=4000)
    session_id: Optional[str] = None
    context_type: Optional[str] = None  # "transaction", "client", "alert"
    context_id: Optional[str] = None  # ID of related entity


class ChatResponse(BaseModel):
    """Schema for chat response."""
    session_id: str
    message: str
    tokens_used: Optional[int] = None
    sources: Optional[List[dict]] = None


class ChatMessageResponse(BaseModel):
    """Schema for a single chat message."""
    id: int
    role: str
    content: str
    timestamp: datetime
    tokens_used: Optional[int] = None
    
    class Config:
        from_attributes = True


class ChatSessionResponse(BaseModel):
    """Schema for chat session response."""
    id: int
    session_id: str
    analyst_id: str
    title: Optional[str] = None
    context_type: Optional[str] = None
    context_id: Optional[str] = None
    status: str
    started_at: datetime
    messages: List[ChatMessageResponse] = []
    
    class Config:
        from_attributes = True

