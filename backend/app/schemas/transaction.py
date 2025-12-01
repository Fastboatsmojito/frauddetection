"""Transaction schemas."""

from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List
from enum import Enum


class TransactionType(str, Enum):
    PAYMENT = "payment"
    STOCK_TRADE = "stock_trade"
    CLAIM = "claim"
    WIRE_TRANSFER = "wire_transfer"
    CARD_PAYMENT = "card_payment"


class TransactionBase(BaseModel):
    """Base transaction schema."""
    type: TransactionType
    amount: float = Field(..., gt=0)
    currency: str = Field(default="USD", max_length=3)
    sender_account: Optional[str] = None
    receiver_account: Optional[str] = None
    ip_address: Optional[str] = None
    device_id: Optional[str] = None
    location_country: Optional[str] = None
    location_city: Optional[str] = None
    merchant_name: Optional[str] = None
    merchant_category: Optional[str] = None
    description: Optional[str] = None


class TransactionCreate(TransactionBase):
    """Schema for creating a transaction."""
    client_id: int
    transaction_date: Optional[datetime] = None


class TransactionResponse(TransactionBase):
    """Schema for transaction response."""
    id: int
    transaction_id: str
    client_id: int
    risk_score: float
    is_flagged: bool
    transaction_date: datetime
    created_at: datetime
    
    class Config:
        from_attributes = True


class TransactionList(BaseModel):
    """Schema for paginated transaction list."""
    items: List[TransactionResponse]
    total: int
    page: int
    page_size: int
    pages: int


class TransactionStats(BaseModel):
    """Transaction statistics."""
    total_transactions: int
    total_amount: float
    flagged_count: int
    average_risk_score: float
    by_type: dict
    by_currency: dict

