"""Fraud detection service with rule-based and ML-based detection."""

from typing import List, Dict, Optional, Tuple
from datetime import datetime, timedelta
import json

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from ..models import Transaction, FraudAlert, Client, RiskLevel, AlertStatus
from ..config import get_settings

settings = get_settings()


class FraudDetectionService:
    """Service for detecting fraudulent transactions."""
    
    # Fraud detection rules
    RULES = {
        "high_amount": {
            "description": "Transaction amount exceeds threshold",
            "threshold": 10000,
            "risk_weight": 0.3,
        },
        "unusual_location": {
            "description": "Transaction from unusual location",
            "risk_weight": 0.25,
        },
        "velocity": {
            "description": "Multiple transactions in short time",
            "threshold": 5,  # transactions
            "window_minutes": 10,
            "risk_weight": 0.35,
        },
        "new_device": {
            "description": "Transaction from new device",
            "risk_weight": 0.15,
        },
        "odd_hours": {
            "description": "Transaction at unusual hours",
            "start_hour": 23,
            "end_hour": 5,
            "risk_weight": 0.1,
        },
        "high_risk_merchant": {
            "description": "Transaction with high-risk merchant category",
            "categories": ["gambling", "crypto", "money_transfer", "adult"],
            "risk_weight": 0.2,
        },
    }
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def analyze_transaction(
        self, 
        transaction: Transaction
    ) -> Tuple[float, List[Dict], RiskLevel]:
        """
        Analyze a transaction for fraud indicators.
        
        Returns:
            Tuple of (risk_score, triggered_rules, risk_level)
        """
        triggered_rules = []
        risk_score = 0.0
        
        # Check high amount
        if transaction.amount >= self.RULES["high_amount"]["threshold"]:
            triggered_rules.append({
                "rule": "high_amount",
                "description": self.RULES["high_amount"]["description"],
                "details": f"Amount: ${transaction.amount:,.2f}",
            })
            risk_score += self.RULES["high_amount"]["risk_weight"]
        
        # Check velocity (multiple transactions in short time)
        velocity_score = await self._check_velocity(transaction)
        if velocity_score > 0:
            triggered_rules.append({
                "rule": "velocity",
                "description": self.RULES["velocity"]["description"],
                "details": f"Multiple transactions detected",
            })
            risk_score += velocity_score
        
        # Check unusual location
        location_score = await self._check_location(transaction)
        if location_score > 0:
            triggered_rules.append({
                "rule": "unusual_location",
                "description": self.RULES["unusual_location"]["description"],
                "details": f"Location: {transaction.location_city}, {transaction.location_country}",
            })
            risk_score += location_score
        
        # Check odd hours
        if self._is_odd_hours(transaction.transaction_date):
            triggered_rules.append({
                "rule": "odd_hours",
                "description": self.RULES["odd_hours"]["description"],
                "details": f"Time: {transaction.transaction_date.strftime('%H:%M')}",
            })
            risk_score += self.RULES["odd_hours"]["risk_weight"]
        
        # Check high-risk merchant
        if transaction.merchant_category and transaction.merchant_category.lower() in self.RULES["high_risk_merchant"]["categories"]:
            triggered_rules.append({
                "rule": "high_risk_merchant",
                "description": self.RULES["high_risk_merchant"]["description"],
                "details": f"Category: {transaction.merchant_category}",
            })
            risk_score += self.RULES["high_risk_merchant"]["risk_weight"]
        
        # Check new device
        device_score = await self._check_new_device(transaction)
        if device_score > 0:
            triggered_rules.append({
                "rule": "new_device",
                "description": self.RULES["new_device"]["description"],
                "details": f"Device: {transaction.device_id}",
            })
            risk_score += device_score
        
        # Normalize risk score
        risk_score = min(risk_score, 1.0)
        
        # Determine risk level
        risk_level = self._get_risk_level(risk_score)
        
        return risk_score, triggered_rules, risk_level
    
    async def _check_velocity(self, transaction: Transaction) -> float:
        """Check for multiple transactions in a short time window."""
        window = timedelta(minutes=self.RULES["velocity"]["window_minutes"])
        start_time = transaction.transaction_date - window
        
        result = await self.db.execute(
            select(func.count(Transaction.id))
            .where(
                Transaction.client_id == transaction.client_id,
                Transaction.transaction_date >= start_time,
                Transaction.transaction_date <= transaction.transaction_date,
                Transaction.id != transaction.id,
            )
        )
        count = result.scalar() or 0
        
        if count >= self.RULES["velocity"]["threshold"]:
            return self.RULES["velocity"]["risk_weight"]
        elif count >= self.RULES["velocity"]["threshold"] // 2:
            return self.RULES["velocity"]["risk_weight"] * 0.5
        
        return 0.0
    
    async def _check_location(self, transaction: Transaction) -> float:
        """Check if transaction is from an unusual location."""
        if not transaction.location_country:
            return 0.0
        
        # Get client's most common locations
        result = await self.db.execute(
            select(Transaction.location_country)
            .where(
                Transaction.client_id == transaction.client_id,
                Transaction.id != transaction.id,
            )
            .group_by(Transaction.location_country)
            .order_by(func.count(Transaction.id).desc())
            .limit(3)
        )
        common_locations = [row[0] for row in result.fetchall() if row[0]]
        
        if common_locations and transaction.location_country not in common_locations:
            return self.RULES["unusual_location"]["risk_weight"]
        
        return 0.0
    
    async def _check_new_device(self, transaction: Transaction) -> float:
        """Check if transaction is from a new device."""
        if not transaction.device_id:
            return 0.0
        
        result = await self.db.execute(
            select(func.count(Transaction.id))
            .where(
                Transaction.client_id == transaction.client_id,
                Transaction.device_id == transaction.device_id,
                Transaction.id != transaction.id,
            )
        )
        count = result.scalar() or 0
        
        if count == 0:
            return self.RULES["new_device"]["risk_weight"]
        
        return 0.0
    
    def _is_odd_hours(self, dt: datetime) -> bool:
        """Check if transaction is at odd hours."""
        hour = dt.hour
        start = self.RULES["odd_hours"]["start_hour"]
        end = self.RULES["odd_hours"]["end_hour"]
        
        if start > end:  # Crosses midnight
            return hour >= start or hour <= end
        return start <= hour <= end
    
    def _get_risk_level(self, score: float) -> RiskLevel:
        """Convert risk score to risk level."""
        if score >= settings.HIGH_RISK_THRESHOLD:
            return RiskLevel.CRITICAL
        elif score >= settings.MEDIUM_RISK_THRESHOLD:
            return RiskLevel.HIGH
        elif score >= 0.3:
            return RiskLevel.MEDIUM
        return RiskLevel.LOW
    
    async def create_alert_if_needed(
        self,
        transaction: Transaction,
        risk_score: float,
        triggered_rules: List[Dict],
        risk_level: RiskLevel,
    ) -> Optional[FraudAlert]:
        """Create a fraud alert if risk level is medium or higher."""
        if risk_level in [RiskLevel.LOW]:
            return None
        
        # Generate alert ID
        alert_id = f"ALT-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}-{transaction.id}"
        
        alert = FraudAlert(
            alert_id=alert_id,
            transaction_id=transaction.id,
            risk_level=risk_level,
            risk_score=risk_score,
            status=AlertStatus.PENDING,
            detection_method="Rule-based Analysis",
            detection_rules=json.dumps(triggered_rules),
            detected_at=datetime.utcnow(),
        )
        
        self.db.add(alert)
        
        # Update transaction
        transaction.is_flagged = 1
        transaction.risk_score = risk_score
        
        await self.db.commit()
        await self.db.refresh(alert)
        
        return alert
    
    async def get_client_risk_profile(self, client_id: int) -> Dict:
        """Get comprehensive risk profile for a client."""
        # Get client
        result = await self.db.execute(
            select(Client).where(Client.id == client_id)
        )
        client = result.scalar_one_or_none()
        
        if not client:
            return {}
        
        # Get transaction stats
        result = await self.db.execute(
            select(
                func.count(Transaction.id),
                func.sum(Transaction.amount),
                func.avg(Transaction.risk_score),
            ).where(Transaction.client_id == client_id)
        )
        tx_stats = result.fetchone()
        
        # Get flagged transactions
        result = await self.db.execute(
            select(func.count(Transaction.id))
            .where(
                Transaction.client_id == client_id,
                Transaction.is_flagged == 1,
            )
        )
        flagged_count = result.scalar() or 0
        
        return {
            "client_id": client.client_id,
            "risk_score": client.risk_score,
            "risk_category": client.risk_category,
            "total_transactions": tx_stats[0] or 0,
            "total_amount": float(tx_stats[1] or 0),
            "average_risk_score": float(tx_stats[2] or 0),
            "flagged_transactions": flagged_count,
            "kyc_verified": bool(client.kyc_verified),
        }

