"""Client API routes."""

from typing import Optional
from datetime import datetime
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from ..database import get_db
from ..models import Client, Transaction
from ..schemas.client import (
    ClientCreate,
    ClientResponse,
    ClientList,
)
from ..services.fraud_detection import FraudDetectionService
from ..services.ai_analysis import AIAnalysisService

router = APIRouter(prefix="/clients", tags=["Clients"])


@router.get("", response_model=ClientList)
async def list_clients(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    risk_category: Optional[str] = None,
    account_status: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    """Get paginated list of clients."""
    query = select(Client)
    count_query = select(func.count(Client.id))
    
    if risk_category:
        query = query.where(Client.risk_category == risk_category)
        count_query = count_query.where(Client.risk_category == risk_category)
    
    if account_status:
        query = query.where(Client.account_status == account_status)
        count_query = count_query.where(Client.account_status == account_status)
    
    result = await db.execute(count_query)
    total = result.scalar() or 0
    
    offset = (page - 1) * page_size
    query = query.order_by(Client.created_at.desc()).offset(offset).limit(page_size)
    
    result = await db.execute(query)
    clients = result.scalars().all()
    
    return ClientList(
        items=[ClientResponse.model_validate(c) for c in clients],
        total=total,
        page=page,
        page_size=page_size,
        pages=(total + page_size - 1) // page_size,
    )


@router.get("/{client_id}", response_model=ClientResponse)
async def get_client(
    client_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Get a specific client."""
    result = await db.execute(
        select(Client).where(Client.id == client_id)
    )
    client = result.scalar_one_or_none()
    
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")
    
    return ClientResponse.model_validate(client)


@router.post("", response_model=ClientResponse)
async def create_client(
    data: ClientCreate,
    db: AsyncSession = Depends(get_db),
):
    """Create a new client."""
    # Check if email exists
    result = await db.execute(
        select(Client).where(Client.email == data.email)
    )
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Email already registered")
    
    client_id = f"CLT-{uuid.uuid4().hex[:8].upper()}"
    
    client = Client(
        client_id=client_id,
        first_name=data.first_name,
        last_name=data.last_name,
        email=data.email,
        phone=data.phone,
        address=data.address,
        city=data.city,
        country=data.country,
        postal_code=data.postal_code,
        account_type=data.account_type,
        registration_date=datetime.utcnow(),
        last_activity=datetime.utcnow(),
    )
    
    db.add(client)
    await db.commit()
    await db.refresh(client)
    
    return ClientResponse.model_validate(client)


@router.get("/{client_id}/risk-profile")
async def get_client_risk_profile(
    client_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Get detailed risk profile for a client."""
    fraud_service = FraudDetectionService(db)
    profile = await fraud_service.get_client_risk_profile(client_id)
    
    if not profile:
        raise HTTPException(status_code=404, detail="Client not found")
    
    return profile


@router.get("/{client_id}/analyze")
async def analyze_client(
    client_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Get AI-powered analysis for a client."""
    ai_service = AIAnalysisService(db)
    return await ai_service.analyze_client(client_id)


@router.get("/{client_id}/transactions")
async def get_client_transactions(
    client_id: int,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """Get transactions for a specific client."""
    # Verify client exists
    result = await db.execute(
        select(Client).where(Client.id == client_id)
    )
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Client not found")
    
    # Get transactions
    count_result = await db.execute(
        select(func.count(Transaction.id))
        .where(Transaction.client_id == client_id)
    )
    total = count_result.scalar() or 0
    
    offset = (page - 1) * page_size
    result = await db.execute(
        select(Transaction)
        .where(Transaction.client_id == client_id)
        .order_by(Transaction.transaction_date.desc())
        .offset(offset)
        .limit(page_size)
    )
    transactions = result.scalars().all()
    
    return {
        "items": [
            {
                "id": t.id,
                "transaction_id": t.transaction_id,
                "type": t.type.value,
                "amount": t.amount,
                "risk_score": t.risk_score,
                "is_flagged": bool(t.is_flagged),
                "transaction_date": t.transaction_date.isoformat(),
            }
            for t in transactions
        ],
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": (total + page_size - 1) // page_size,
    }


@router.patch("/{client_id}/risk")
async def update_client_risk(
    client_id: int,
    risk_score: float,
    risk_category: str,
    db: AsyncSession = Depends(get_db),
):
    """Update client risk score and category."""
    result = await db.execute(
        select(Client).where(Client.id == client_id)
    )
    client = result.scalar_one_or_none()
    
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")
    
    client.risk_score = risk_score
    client.risk_category = risk_category
    
    await db.commit()
    
    return {"message": "Risk profile updated"}

