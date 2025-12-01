"""Fraud alert model for tracking detected fraud."""

from sqlalchemy import Column, Integer, String, Float, DateTime, Enum, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from .base import Base, TimestampMixin


class AlertStatus(str, enum.Enum):
    """Status of fraud alert."""
    PENDING = "pending"
    INVESTIGATING = "investigating"
    CONFIRMED_FRAUD = "confirmed_fraud"
    FALSE_POSITIVE = "false_positive"
    RESOLVED = "resolved"


class RiskLevel(str, enum.Enum):
    """Risk level classification."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class FraudAlert(Base, TimestampMixin):
    """Fraud alert model for flagged transactions."""
    
    __tablename__ = "fraud_alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    alert_id = Column(String(50), unique=True, index=True, nullable=False)
    
    # Related transaction
    transaction_id = Column(Integer, ForeignKey("transactions.id"), nullable=False)
    
    # Alert details
    risk_level = Column(Enum(RiskLevel), nullable=False)
    risk_score = Column(Float, nullable=False)
    status = Column(Enum(AlertStatus), default=AlertStatus.PENDING)
    
    # Detection info
    detection_method = Column(String(100))  # e.g., "ML Model", "Rule-based", "AI Analysis"
    detection_rules = Column(Text)  # JSON list of triggered rules
    
    # AI Analysis
    ai_analysis = Column(Text)  # AI-generated analysis
    ai_recommendation = Column(Text)  # AI recommendation for action
    
    # Investigation
    assigned_analyst = Column(String(100))
    investigation_notes = Column(Text)
    resolution_notes = Column(Text)
    
    # Timestamps
    detected_at = Column(DateTime, default=datetime.utcnow)
    resolved_at = Column(DateTime)
    
    # Relationships
    transaction = relationship("Transaction", back_populates="fraud_alerts")
    
    def __repr__(self):
        return f"<FraudAlert {self.alert_id}: {self.risk_level.value}>"

