"""Transaction model for payment and trading data."""

from sqlalchemy import Column, Integer, String, Float, DateTime, Enum, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from .base import Base, TimestampMixin


class TransactionType(str, enum.Enum):
    """Type of transaction."""
    PAYMENT = "payment"
    STOCK_TRADE = "stock_trade"
    CLAIM = "claim"
    WIRE_TRANSFER = "wire_transfer"
    CARD_PAYMENT = "card_payment"


class Transaction(Base, TimestampMixin):
    """Transaction model representing payments, trades, and claims."""
    
    __tablename__ = "transactions"
    
    id = Column(Integer, primary_key=True, index=True)
    transaction_id = Column(String(50), unique=True, index=True, nullable=False)
    
    # Transaction details
    type = Column(Enum(TransactionType), nullable=False)
    amount = Column(Float, nullable=False)
    currency = Column(String(3), default="USD")
    
    # Parties involved
    client_id = Column(Integer, ForeignKey("clients.id"), nullable=False)
    sender_account = Column(String(50))
    receiver_account = Column(String(50))
    
    # Location and device info
    ip_address = Column(String(45))
    device_id = Column(String(100))
    location_country = Column(String(100))
    location_city = Column(String(100))
    
    # Additional metadata
    merchant_name = Column(String(200))
    merchant_category = Column(String(100))
    description = Column(Text)
    
    # Risk assessment
    risk_score = Column(Float, default=0.0)
    is_flagged = Column(Integer, default=0)
    
    # Timestamps
    transaction_date = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    client = relationship("Client", back_populates="transactions")
    fraud_alerts = relationship("FraudAlert", back_populates="transaction")
    
    def __repr__(self):
        return f"<Transaction {self.transaction_id}: {self.type.value} ${self.amount}>"

