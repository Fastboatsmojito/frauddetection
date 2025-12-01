"""Client schemas."""

from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional, List


class ClientBase(BaseModel):
    """Base client schema."""
    first_name: str = Field(..., max_length=100)
    last_name: str = Field(..., max_length=100)
    email: EmailStr
    phone: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    country: Optional[str] = None
    postal_code: Optional[str] = None
    account_type: Optional[str] = "individual"


class ClientCreate(ClientBase):
    """Schema for creating a client."""
    pass


class ClientResponse(ClientBase):
    """Schema for client response."""
    id: int
    client_id: str
    account_status: str
    risk_score: float
    risk_category: str
    total_transactions: int
    total_amount: float
    flagged_transactions: int
    kyc_verified: bool
    registration_date: datetime
    last_activity: datetime
    
    class Config:
        from_attributes = True


class ClientList(BaseModel):
    """Schema for paginated client list."""
    items: List[ClientResponse]
    total: int
    page: int
    page_size: int
    pages: int


class ClientRiskProfile(BaseModel):
    """Client risk profile analysis."""
    client_id: str
    risk_score: float
    risk_category: str
    risk_factors: List[str]
    transaction_patterns: dict
    recommendations: List[str]

