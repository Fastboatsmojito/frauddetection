"""Transaction API routes."""

from typing import Optional
from datetime import datetime
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from ..database import get_db
from ..models import Transaction, TransactionType
from ..schemas.transaction import (
    TransactionCreate,
    TransactionResponse,
    TransactionList,
    TransactionStats,
)
from ..services.fraud_detection import FraudDetectionService
from ..services.ai_analysis import AIAnalysisService

router = APIRouter(prefix="/transactions", tags=["Transactions"])


@router.get("", response_model=TransactionList)
async def list_transactions(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    type: Optional[TransactionType] = None,
    flagged: Optional[bool] = None,
    min_amount: Optional[float] = None,
    max_amount: Optional[float] = None,
    client_id: Optional[int] = None,
    db: AsyncSession = Depends(get_db),
):
    """Get paginated list of transactions with filters."""
    query = select(Transaction)
    count_query = select(func.count(Transaction.id))
    
    # Apply filters
    if type:
        query = query.where(Transaction.type == type)
        count_query = count_query.where(Transaction.type == type)
    
    if flagged is not None:
        query = query.where(Transaction.is_flagged == (1 if flagged else 0))
        count_query = count_query.where(Transaction.is_flagged == (1 if flagged else 0))
    
    if min_amount is not None:
        query = query.where(Transaction.amount >= min_amount)
        count_query = count_query.where(Transaction.amount >= min_amount)
    
    if max_amount is not None:
        query = query.where(Transaction.amount <= max_amount)
        count_query = count_query.where(Transaction.amount <= max_amount)
    
    if client_id is not None:
        query = query.where(Transaction.client_id == client_id)
        count_query = count_query.where(Transaction.client_id == client_id)
    
    # Get total count
    result = await db.execute(count_query)
    total = result.scalar() or 0
    
    # Apply pagination
    offset = (page - 1) * page_size
    query = query.order_by(Transaction.transaction_date.desc()).offset(offset).limit(page_size)
    
    result = await db.execute(query)
    transactions = result.scalars().all()
    
    return TransactionList(
        items=[TransactionResponse.model_validate(t) for t in transactions],
        total=total,
        page=page,
        page_size=page_size,
        pages=(total + page_size - 1) // page_size,
    )


@router.get("/stats", response_model=TransactionStats)
async def get_transaction_stats(
    db: AsyncSession = Depends(get_db),
):
    """Get transaction statistics."""
    # Total transactions and amount
    result = await db.execute(
        select(
            func.count(Transaction.id),
            func.sum(Transaction.amount),
            func.avg(Transaction.risk_score),
        )
    )
    total, total_amount, avg_risk = result.fetchone()
    
    # Flagged count
    result = await db.execute(
        select(func.count(Transaction.id))
        .where(Transaction.is_flagged == 1)
    )
    flagged_count = result.scalar() or 0
    
    # By type
    result = await db.execute(
        select(Transaction.type, func.count(Transaction.id))
        .group_by(Transaction.type)
    )
    by_type = {str(row[0].value): row[1] for row in result.fetchall()}
    
    # By currency
    result = await db.execute(
        select(Transaction.currency, func.count(Transaction.id))
        .group_by(Transaction.currency)
    )
    by_currency = {row[0]: row[1] for row in result.fetchall()}
    
    return TransactionStats(
        total_transactions=total or 0,
        total_amount=float(total_amount or 0),
        flagged_count=flagged_count,
        average_risk_score=float(avg_risk or 0),
        by_type=by_type,
        by_currency=by_currency,
    )


@router.get("/{transaction_id}", response_model=TransactionResponse)
async def get_transaction(
    transaction_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Get a specific transaction by ID."""
    result = await db.execute(
        select(Transaction).where(Transaction.id == transaction_id)
    )
    transaction = result.scalar_one_or_none()
    
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    
    return TransactionResponse.model_validate(transaction)


@router.post("", response_model=TransactionResponse)
async def create_transaction(
    data: TransactionCreate,
    db: AsyncSession = Depends(get_db),
):
    """Create a new transaction and run fraud analysis."""
    # Generate transaction ID
    tx_id = f"TX-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}-{uuid.uuid4().hex[:8].upper()}"
    
    transaction = Transaction(
        transaction_id=tx_id,
        type=data.type,
        amount=data.amount,
        currency=data.currency,
        client_id=data.client_id,
        sender_account=data.sender_account,
        receiver_account=data.receiver_account,
        ip_address=data.ip_address,
        device_id=data.device_id,
        location_country=data.location_country,
        location_city=data.location_city,
        merchant_name=data.merchant_name,
        merchant_category=data.merchant_category,
        description=data.description,
        transaction_date=data.transaction_date or datetime.utcnow(),
    )
    
    db.add(transaction)
    await db.commit()
    await db.refresh(transaction)
    
    # Run fraud detection
    fraud_service = FraudDetectionService(db)
    risk_score, triggered_rules, risk_level = await fraud_service.analyze_transaction(transaction)
    
    # Create alert if needed
    await fraud_service.create_alert_if_needed(
        transaction, risk_score, triggered_rules, risk_level
    )
    
    await db.refresh(transaction)
    return TransactionResponse.model_validate(transaction)


@router.get("/{transaction_id}/analyze")
async def analyze_transaction(
    transaction_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Get AI-powered analysis for a transaction."""
    ai_service = AIAnalysisService(db)
    return await ai_service.analyze_transaction(transaction_id)


@router.post("/{transaction_id}/reanalyze")
async def reanalyze_transaction(
    transaction_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Re-run fraud analysis on a transaction."""
    result = await db.execute(
        select(Transaction).where(Transaction.id == transaction_id)
    )
    transaction = result.scalar_one_or_none()
    
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    
    fraud_service = FraudDetectionService(db)
    risk_score, triggered_rules, risk_level = await fraud_service.analyze_transaction(transaction)
    
    # Update transaction
    transaction.risk_score = risk_score
    await db.commit()
    
    return {
        "transaction_id": transaction.transaction_id,
        "risk_score": risk_score,
        "risk_level": risk_level.value,
        "triggered_rules": triggered_rules,
    }

