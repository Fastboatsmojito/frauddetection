"""Analytics and dashboard API routes."""

from datetime import datetime, timedelta
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_

from ..database import get_db
from ..models import Transaction, FraudAlert, Client, AlertStatus, RiskLevel
from ..schemas.analytics import DashboardStats, RiskDistribution

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/dashboard", response_model=DashboardStats)
async def get_dashboard_stats(
    days: int = Query(30, ge=1, le=365),
    db: AsyncSession = Depends(get_db),
):
    """Get dashboard statistics."""
    now = datetime.utcnow()
    period_start = now - timedelta(days=days)
    prev_period_start = period_start - timedelta(days=days)
    
    # Current period stats
    result = await db.execute(
        select(
            func.count(Transaction.id),
            func.sum(Transaction.amount),
        ).where(Transaction.transaction_date >= period_start)
    )
    tx_count, tx_amount = result.fetchone()
    tx_count = tx_count or 0
    tx_amount = float(tx_amount or 0)
    
    # Previous period for comparison
    result = await db.execute(
        select(
            func.count(Transaction.id),
            func.sum(Transaction.amount),
        ).where(
            and_(
                Transaction.transaction_date >= prev_period_start,
                Transaction.transaction_date < period_start,
            )
        )
    )
    prev_tx_count, prev_tx_amount = result.fetchone()
    prev_tx_count = prev_tx_count or 0
    prev_tx_amount = float(prev_tx_amount or 0)
    
    # Alert stats
    result = await db.execute(
        select(func.count(FraudAlert.id))
        .where(FraudAlert.detected_at >= period_start)
    )
    total_alerts = result.scalar() or 0
    
    result = await db.execute(
        select(func.count(FraudAlert.id))
        .where(
            and_(
                FraudAlert.detected_at >= prev_period_start,
                FraudAlert.detected_at < period_start,
            )
        )
    )
    prev_alerts = result.scalar() or 0
    
    # Pending alerts
    result = await db.execute(
        select(func.count(FraudAlert.id))
        .where(FraudAlert.status == AlertStatus.PENDING)
    )
    pending_alerts = result.scalar() or 0
    
    # High risk alerts
    result = await db.execute(
        select(func.count(FraudAlert.id))
        .where(
            and_(
                FraudAlert.risk_level.in_([RiskLevel.HIGH, RiskLevel.CRITICAL]),
                FraudAlert.status.in_([AlertStatus.PENDING, AlertStatus.INVESTIGATING]),
            )
        )
    )
    high_risk = result.scalar() or 0
    
    # False positive rate
    result = await db.execute(
        select(func.count(FraudAlert.id))
        .where(FraudAlert.status == AlertStatus.FALSE_POSITIVE)
    )
    false_positives = result.scalar() or 0
    
    result = await db.execute(
        select(func.count(FraudAlert.id))
        .where(FraudAlert.status.in_([AlertStatus.CONFIRMED_FRAUD, AlertStatus.FALSE_POSITIVE]))
    )
    resolved = result.scalar() or 0
    
    fp_rate = (false_positives / resolved * 100) if resolved > 0 else 0
    
    # Detection rate
    result = await db.execute(
        select(func.count(Transaction.id))
        .where(Transaction.is_flagged == 1)
    )
    flagged = result.scalar() or 0
    detection_rate = (flagged / tx_count * 100) if tx_count > 0 else 0
    
    # Calculate changes
    tx_change = ((tx_count - prev_tx_count) / prev_tx_count * 100) if prev_tx_count > 0 else 0
    alert_change = ((total_alerts - prev_alerts) / prev_alerts * 100) if prev_alerts > 0 else 0
    amount_change = ((tx_amount - prev_tx_amount) / prev_tx_amount * 100) if prev_tx_amount > 0 else 0
    
    return DashboardStats(
        total_transactions=tx_count,
        total_amount=tx_amount,
        total_alerts=total_alerts,
        pending_alerts=pending_alerts,
        high_risk_alerts=high_risk,
        false_positive_rate=round(fp_rate, 2),
        detection_rate=round(detection_rate, 2),
        transactions_change=round(tx_change, 2),
        alerts_change=round(alert_change, 2),
        amount_change=round(amount_change, 2),
    )


@router.get("/risk-distribution", response_model=RiskDistribution)
async def get_risk_distribution(
    db: AsyncSession = Depends(get_db),
):
    """Get distribution of alerts by risk level."""
    result = await db.execute(
        select(FraudAlert.risk_level, func.count(FraudAlert.id))
        .group_by(FraudAlert.risk_level)
    )
    counts = {row[0]: row[1] for row in result.fetchall()}
    
    low = counts.get(RiskLevel.LOW, 0)
    medium = counts.get(RiskLevel.MEDIUM, 0)
    high = counts.get(RiskLevel.HIGH, 0)
    critical = counts.get(RiskLevel.CRITICAL, 0)
    
    total = low + medium + high + critical
    
    return RiskDistribution(
        low=low,
        medium=medium,
        high=high,
        critical=critical,
        low_percentage=round(low / total * 100, 2) if total > 0 else 0,
        medium_percentage=round(medium / total * 100, 2) if total > 0 else 0,
        high_percentage=round(high / total * 100, 2) if total > 0 else 0,
        critical_percentage=round(critical / total * 100, 2) if total > 0 else 0,
    )


@router.get("/trends")
async def get_fraud_trends(
    period: str = Query("daily", regex="^(daily|weekly|monthly)$"),
    days: int = Query(30, ge=1, le=365),
    db: AsyncSession = Depends(get_db),
):
    """Get fraud trends over time."""
    now = datetime.utcnow()
    start_date = now - timedelta(days=days)
    
    # Get alerts over time
    result = await db.execute(
        select(
            func.date(FraudAlert.detected_at),
            func.count(FraudAlert.id),
        )
        .where(FraudAlert.detected_at >= start_date)
        .group_by(func.date(FraudAlert.detected_at))
        .order_by(func.date(FraudAlert.detected_at))
    )
    alerts_data = [
        {"date": str(row[0]), "count": row[1]}
        for row in result.fetchall()
    ]
    
    # Get transaction amounts over time
    result = await db.execute(
        select(
            func.date(Transaction.transaction_date),
            func.sum(Transaction.amount),
        )
        .where(Transaction.transaction_date >= start_date)
        .group_by(func.date(Transaction.transaction_date))
        .order_by(func.date(Transaction.transaction_date))
    )
    amounts_data = [
        {"date": str(row[0]), "amount": float(row[1] or 0)}
        for row in result.fetchall()
    ]
    
    return {
        "period": period,
        "start_date": start_date.isoformat(),
        "end_date": now.isoformat(),
        "alerts_over_time": alerts_data,
        "amounts_over_time": amounts_data,
    }


@router.get("/top-risks")
async def get_top_risks(
    limit: int = Query(10, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
):
    """Get top risk clients and transactions."""
    # Top risk clients
    result = await db.execute(
        select(Client)
        .order_by(Client.risk_score.desc())
        .limit(limit)
    )
    top_clients = [
        {
            "client_id": c.client_id,
            "name": c.full_name,
            "risk_score": c.risk_score,
            "risk_category": c.risk_category,
            "flagged_transactions": c.flagged_transactions,
        }
        for c in result.scalars().all()
    ]
    
    # Recent high-risk alerts
    result = await db.execute(
        select(FraudAlert)
        .where(FraudAlert.risk_level.in_([RiskLevel.HIGH, RiskLevel.CRITICAL]))
        .order_by(FraudAlert.detected_at.desc())
        .limit(limit)
    )
    high_risk_alerts = [
        {
            "alert_id": a.alert_id,
            "risk_level": a.risk_level.value,
            "risk_score": a.risk_score,
            "status": a.status.value,
            "detected_at": a.detected_at.isoformat(),
        }
        for a in result.scalars().all()
    ]
    
    return {
        "top_risk_clients": top_clients,
        "high_risk_alerts": high_risk_alerts,
    }


@router.get("/geographic")
async def get_geographic_distribution(
    db: AsyncSession = Depends(get_db),
):
    """Get geographic distribution of transactions and fraud."""
    # Transactions by country
    result = await db.execute(
        select(
            Transaction.location_country,
            func.count(Transaction.id),
            func.sum(Transaction.amount),
            func.avg(Transaction.risk_score),
        )
        .where(Transaction.location_country.isnot(None))
        .group_by(Transaction.location_country)
        .order_by(func.count(Transaction.id).desc())
        .limit(20)
    )
    
    countries = [
        {
            "country": row[0],
            "transaction_count": row[1],
            "total_amount": float(row[2] or 0),
            "avg_risk_score": round(float(row[3] or 0), 3),
        }
        for row in result.fetchall()
    ]
    
    return {"countries": countries}

