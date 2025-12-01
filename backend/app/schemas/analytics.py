"""Analytics and dashboard schemas."""

from pydantic import BaseModel
from datetime import datetime
from typing import List, Dict, Optional


class DashboardStats(BaseModel):
    """Dashboard statistics overview."""
    total_transactions: int
    total_amount: float
    total_alerts: int
    pending_alerts: int
    high_risk_alerts: int
    false_positive_rate: float
    detection_rate: float
    average_resolution_time: Optional[float] = None  # in hours
    
    # Comparison with previous period
    transactions_change: float  # percentage
    alerts_change: float  # percentage
    amount_change: float  # percentage


class TimeSeriesData(BaseModel):
    """Time series data point."""
    timestamp: datetime
    value: float
    label: Optional[str] = None


class FraudTrends(BaseModel):
    """Fraud trends over time."""
    period: str  # "daily", "weekly", "monthly"
    start_date: datetime
    end_date: datetime
    
    alerts_over_time: List[TimeSeriesData]
    amount_over_time: List[TimeSeriesData]
    risk_score_trend: List[TimeSeriesData]


class RiskDistribution(BaseModel):
    """Distribution of risk levels."""
    low: int
    medium: int
    high: int
    critical: int
    
    low_percentage: float
    medium_percentage: float
    high_percentage: float
    critical_percentage: float


class FraudByType(BaseModel):
    """Fraud statistics by transaction type."""
    type: str
    count: int
    amount: float
    percentage: float


class GeographicDistribution(BaseModel):
    """Geographic distribution of fraud."""
    country: str
    count: int
    amount: float
    risk_level: str


class AnalystPerformance(BaseModel):
    """Analyst performance metrics."""
    analyst_id: str
    cases_handled: int
    cases_resolved: int
    average_resolution_time: float
    accuracy_rate: float  # correct fraud/false positive classification

