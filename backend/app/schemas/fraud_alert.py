"""Fraud alert schemas."""

from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List
from enum import Enum


class AlertStatus(str, Enum):
    PENDING = "pending"
    INVESTIGATING = "investigating"
    CONFIRMED_FRAUD = "confirmed_fraud"
    FALSE_POSITIVE = "false_positive"
    RESOLVED = "resolved"


class RiskLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class FraudAlertBase(BaseModel):
    """Base fraud alert schema."""
    risk_level: RiskLevel
    risk_score: float = Field(..., ge=0, le=1)
    detection_method: Optional[str] = None
    detection_rules: Optional[str] = None


class FraudAlertCreate(FraudAlertBase):
    """Schema for creating a fraud alert."""
    transaction_id: int


class FraudAlertUpdate(BaseModel):
    """Schema for updating a fraud alert."""
    status: Optional[AlertStatus] = None
    assigned_analyst: Optional[str] = None
    investigation_notes: Optional[str] = None
    resolution_notes: Optional[str] = None
    ai_analysis: Optional[str] = None
    ai_recommendation: Optional[str] = None


class FraudAlertResponse(FraudAlertBase):
    """Schema for fraud alert response."""
    id: int
    alert_id: str
    transaction_id: int
    status: AlertStatus
    ai_analysis: Optional[str] = None
    ai_recommendation: Optional[str] = None
    assigned_analyst: Optional[str] = None
    investigation_notes: Optional[str] = None
    resolution_notes: Optional[str] = None
    detected_at: datetime
    resolved_at: Optional[datetime] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class FraudAlertList(BaseModel):
    """Schema for paginated fraud alert list."""
    items: List[FraudAlertResponse]
    total: int
    page: int
    page_size: int
    pages: int

