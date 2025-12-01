"""Fraud alert API routes."""

from typing import Optional
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from ..database import get_db
from ..models import FraudAlert, AlertStatus, RiskLevel
from ..schemas.fraud_alert import (
    FraudAlertResponse,
    FraudAlertUpdate,
    FraudAlertList,
)
from ..services.ai_analysis import AIAnalysisService

router = APIRouter(prefix="/alerts", tags=["Fraud Alerts"])


@router.get("", response_model=FraudAlertList)
async def list_alerts(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: Optional[AlertStatus] = None,
    risk_level: Optional[RiskLevel] = None,
    assigned_to: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    """Get paginated list of fraud alerts."""
    query = select(FraudAlert)
    count_query = select(func.count(FraudAlert.id))
    
    if status:
        query = query.where(FraudAlert.status == status)
        count_query = count_query.where(FraudAlert.status == status)
    
    if risk_level:
        query = query.where(FraudAlert.risk_level == risk_level)
        count_query = count_query.where(FraudAlert.risk_level == risk_level)
    
    if assigned_to:
        query = query.where(FraudAlert.assigned_analyst == assigned_to)
        count_query = count_query.where(FraudAlert.assigned_analyst == assigned_to)
    
    result = await db.execute(count_query)
    total = result.scalar() or 0
    
    offset = (page - 1) * page_size
    query = query.order_by(FraudAlert.detected_at.desc()).offset(offset).limit(page_size)
    
    result = await db.execute(query)
    alerts = result.scalars().all()
    
    return FraudAlertList(
        items=[FraudAlertResponse.model_validate(a) for a in alerts],
        total=total,
        page=page,
        page_size=page_size,
        pages=(total + page_size - 1) // page_size,
    )


@router.get("/summary")
async def get_alerts_summary(
    db: AsyncSession = Depends(get_db),
):
    """Get summary of fraud alerts."""
    # Total by status
    result = await db.execute(
        select(FraudAlert.status, func.count(FraudAlert.id))
        .group_by(FraudAlert.status)
    )
    by_status = {str(row[0].value): row[1] for row in result.fetchall()}
    
    # Total by risk level
    result = await db.execute(
        select(FraudAlert.risk_level, func.count(FraudAlert.id))
        .group_by(FraudAlert.risk_level)
    )
    by_risk = {str(row[0].value): row[1] for row in result.fetchall()}
    
    # Pending count
    result = await db.execute(
        select(func.count(FraudAlert.id))
        .where(FraudAlert.status == AlertStatus.PENDING)
    )
    pending = result.scalar() or 0
    
    # High/Critical unresolved
    result = await db.execute(
        select(func.count(FraudAlert.id))
        .where(
            FraudAlert.risk_level.in_([RiskLevel.HIGH, RiskLevel.CRITICAL]),
            FraudAlert.status.in_([AlertStatus.PENDING, AlertStatus.INVESTIGATING]),
        )
    )
    high_priority = result.scalar() or 0
    
    return {
        "by_status": by_status,
        "by_risk_level": by_risk,
        "pending_count": pending,
        "high_priority_count": high_priority,
    }


@router.get("/{alert_id}", response_model=FraudAlertResponse)
async def get_alert(
    alert_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Get a specific fraud alert."""
    result = await db.execute(
        select(FraudAlert).where(FraudAlert.id == alert_id)
    )
    alert = result.scalar_one_or_none()
    
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    return FraudAlertResponse.model_validate(alert)


@router.patch("/{alert_id}", response_model=FraudAlertResponse)
async def update_alert(
    alert_id: int,
    data: FraudAlertUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Update a fraud alert."""
    result = await db.execute(
        select(FraudAlert).where(FraudAlert.id == alert_id)
    )
    alert = result.scalar_one_or_none()
    
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    # Update fields
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(alert, field, value)
    
    # Set resolved timestamp if resolving
    if data.status in [AlertStatus.CONFIRMED_FRAUD, AlertStatus.FALSE_POSITIVE, AlertStatus.RESOLVED]:
        alert.resolved_at = datetime.utcnow()
    
    await db.commit()
    await db.refresh(alert)
    
    return FraudAlertResponse.model_validate(alert)


@router.post("/{alert_id}/assign")
async def assign_alert(
    alert_id: int,
    analyst_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Assign an alert to an analyst."""
    result = await db.execute(
        select(FraudAlert).where(FraudAlert.id == alert_id)
    )
    alert = result.scalar_one_or_none()
    
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    alert.assigned_analyst = analyst_id
    alert.status = AlertStatus.INVESTIGATING
    
    await db.commit()
    
    return {"message": f"Alert assigned to {analyst_id}"}


@router.post("/{alert_id}/ai-analyze")
async def ai_analyze_alert(
    alert_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Generate AI analysis and recommendation for an alert."""
    result = await db.execute(
        select(FraudAlert).where(FraudAlert.id == alert_id)
    )
    alert = result.scalar_one_or_none()
    
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    ai_service = AIAnalysisService(db)
    recommendation = await ai_service.generate_recommendation(alert_id)
    
    # Save to alert
    alert.ai_recommendation = recommendation
    await db.commit()
    
    return {
        "alert_id": alert.alert_id,
        "recommendation": recommendation,
    }


@router.post("/{alert_id}/resolve")
async def resolve_alert(
    alert_id: int,
    is_fraud: bool,
    resolution_notes: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    """Resolve a fraud alert."""
    result = await db.execute(
        select(FraudAlert).where(FraudAlert.id == alert_id)
    )
    alert = result.scalar_one_or_none()
    
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    alert.status = AlertStatus.CONFIRMED_FRAUD if is_fraud else AlertStatus.FALSE_POSITIVE
    alert.resolution_notes = resolution_notes
    alert.resolved_at = datetime.utcnow()
    
    await db.commit()
    
    return {
        "message": "Alert resolved",
        "status": alert.status.value,
    }

