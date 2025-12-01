"""Chat API routes for AI-assisted fraud analysis."""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from ..database import get_db
from ..models import ChatSession, ChatMessage
from ..schemas.chat import (
    ChatRequest,
    ChatResponse,
    ChatSessionResponse,
)
from ..services.ai_analysis import AIAnalysisService

router = APIRouter(prefix="/chat", tags=["AI Chat"])


@router.post("", response_model=ChatResponse)
async def send_message(
    data: ChatRequest,
    analyst_id: str = "analyst-001",  # Would come from auth in production
    db: AsyncSession = Depends(get_db),
):
    """Send a message to the AI fraud analysis assistant."""
    ai_service = AIAnalysisService(db)
    
    response = await ai_service.chat(
        message=data.message,
        session_id=data.session_id,
        analyst_id=analyst_id,
        context_type=data.context_type,
        context_id=data.context_id,
    )
    
    return ChatResponse(**response)


@router.get("/sessions")
async def list_sessions(
    analyst_id: str = "analyst-001",
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """List chat sessions for an analyst."""
    offset = (page - 1) * page_size
    
    result = await db.execute(
        select(ChatSession)
        .where(ChatSession.analyst_id == analyst_id)
        .order_by(ChatSession.started_at.desc())
        .offset(offset)
        .limit(page_size)
    )
    sessions = result.scalars().all()
    
    return {
        "items": [
            {
                "id": s.id,
                "session_id": s.session_id,
                "title": s.title or f"Session {s.session_id}",
                "context_type": s.context_type,
                "context_id": s.context_id,
                "status": s.status,
                "started_at": s.started_at.isoformat(),
            }
            for s in sessions
        ],
        "page": page,
        "page_size": page_size,
    }


@router.get("/sessions/{session_id}", response_model=ChatSessionResponse)
async def get_session(
    session_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Get a specific chat session with messages."""
    result = await db.execute(
        select(ChatSession).where(ChatSession.session_id == session_id)
    )
    session = result.scalar_one_or_none()
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Get messages
    result = await db.execute(
        select(ChatMessage)
        .where(ChatMessage.session_id == session.id)
        .order_by(ChatMessage.timestamp)
    )
    messages = result.scalars().all()
    
    return ChatSessionResponse(
        id=session.id,
        session_id=session.session_id,
        analyst_id=session.analyst_id,
        title=session.title,
        context_type=session.context_type,
        context_id=session.context_id,
        status=session.status,
        started_at=session.started_at,
        messages=[
            {
                "id": m.id,
                "role": m.role,
                "content": m.content,
                "timestamp": m.timestamp,
                "tokens_used": m.tokens_used,
            }
            for m in messages
        ],
    )


@router.delete("/sessions/{session_id}")
async def delete_session(
    session_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Delete a chat session."""
    result = await db.execute(
        select(ChatSession).where(ChatSession.session_id == session_id)
    )
    session = result.scalar_one_or_none()
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Delete messages first
    await db.execute(
        ChatMessage.__table__.delete().where(ChatMessage.session_id == session.id)
    )
    
    # Delete session
    await db.delete(session)
    await db.commit()
    
    return {"message": "Session deleted"}


@router.post("/sessions/{session_id}/end")
async def end_session(
    session_id: str,
    db: AsyncSession = Depends(get_db),
):
    """End a chat session."""
    result = await db.execute(
        select(ChatSession).where(ChatSession.session_id == session_id)
    )
    session = result.scalar_one_or_none()
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session.status = "ended"
    from datetime import datetime
    session.ended_at = datetime.utcnow()
    
    await db.commit()
    
    return {"message": "Session ended"}

