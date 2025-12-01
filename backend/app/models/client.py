"""Client/Customer model."""

from sqlalchemy import Column, Integer, String, Float, DateTime, Text
from sqlalchemy.orm import relationship
from datetime import datetime

from .base import Base, TimestampMixin


class Client(Base, TimestampMixin):
    """Client model representing customers."""
    
    __tablename__ = "clients"
    
    id = Column(Integer, primary_key=True, index=True)
    client_id = Column(String(50), unique=True, index=True, nullable=False)
    
    # Personal info
    first_name = Column(String(100))
    last_name = Column(String(100))
    email = Column(String(200), unique=True, index=True)
    phone = Column(String(20))
    
    # Address
    address = Column(Text)
    city = Column(String(100))
    country = Column(String(100))
    postal_code = Column(String(20))
    
    # Account info
    account_type = Column(String(50))  # e.g., "individual", "business"
    account_status = Column(String(50), default="active")
    
    # Risk profile
    risk_score = Column(Float, default=0.0)
    risk_category = Column(String(50), default="low")
    
    # Transaction stats
    total_transactions = Column(Integer, default=0)
    total_amount = Column(Float, default=0.0)
    flagged_transactions = Column(Integer, default=0)
    
    # KYC info
    kyc_verified = Column(Integer, default=0)
    kyc_date = Column(DateTime)
    
    # Timestamps
    registration_date = Column(DateTime, default=datetime.utcnow)
    last_activity = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    transactions = relationship("Transaction", back_populates="client")
    chat_sessions = relationship("ChatSession", back_populates="client")
    
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"
    
    def __repr__(self):
        return f"<Client {self.client_id}: {self.full_name}>"

