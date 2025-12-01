"""Chat models for AI-assisted fraud analysis conversations."""

from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime

from .base import Base, TimestampMixin


class ChatSession(Base, TimestampMixin):
    """Chat session for fraud analysis conversations."""
    
    __tablename__ = "chat_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(50), unique=True, index=True, nullable=False)
    
    # Context
    analyst_id = Column(String(100), nullable=False)
    client_id = Column(Integer, ForeignKey("clients.id"), nullable=True)
    
    # Session info
    title = Column(String(200))
    context_type = Column(String(50))  # e.g., "transaction_review", "client_analysis"
    context_id = Column(String(50))  # Related entity ID
    
    # Status
    status = Column(String(50), default="active")
    
    # Timestamps
    started_at = Column(DateTime, default=datetime.utcnow)
    ended_at = Column(DateTime)
    
    # Relationships
    client = relationship("Client", back_populates="chat_sessions")
    messages = relationship("ChatMessage", back_populates="session", order_by="ChatMessage.timestamp")
    
    def __repr__(self):
        return f"<ChatSession {self.session_id}>"


class ChatMessage(Base):
    """Individual chat message in a session."""
    
    __tablename__ = "chat_messages"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Session reference
    session_id = Column(Integer, ForeignKey("chat_sessions.id"), nullable=False)
    
    # Message content
    role = Column(String(20), nullable=False)  # "user", "assistant", "system"
    content = Column(Text, nullable=False)
    
    # Metadata
    tokens_used = Column(Integer)
    model_used = Column(String(50))
    
    # Timestamp
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    session = relationship("ChatSession", back_populates="messages")
    
    def __repr__(self):
        return f"<ChatMessage {self.role}: {self.content[:50]}...>"

