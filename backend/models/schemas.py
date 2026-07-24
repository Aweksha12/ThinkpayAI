from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class TransactionPayload(BaseModel):
    amount: float = Field(..., description="Transaction amount in rupees")
    recipient_upi: str = Field(..., description="Recipient UPI handle/identifier")
    recipient_account_age_days: int = Field(default=30, description="Days since recipient account creation")
    payment_purpose: Optional[str] = Field(default=None, description="Payment purpose/narration (free text, auto-detected if not provided)")
    payer_id: str = Field(default="payer_default", description="Payer identifier")
    payer_baseline_spending: float = Field(default=5000.0, description="Payer's typical spending amount")
    payer_baseline_frequency: int = Field(default=5, description="Payer's typical transactions per week")
    transaction_hour: int = Field(default=12, description="Hour of transaction (0-23)")
    transaction_day_of_week: int = Field(default=0, description="Day of week (0=Monday, 6=Sunday)")
    is_first_time_payment: bool = Field(default=True, description="Whether this is first payment to recipient")


class ContributingFactor(BaseModel):
    factor: str
    contribution: int
    category: str


class FrictionDecision(BaseModel):
    action: str
    message: str
    wait_minutes: Optional[int] = None
    can_override: bool


class ScoringResponse(BaseModel):
    regret_score: int = Field(..., description="Regret Score (0-100)")
    risk_tier: str = Field(..., description="Risk tier label")
    contributing_factors: List[ContributingFactor]
    friction_decision: FrictionDecision
    recipient_trust_score: float
    context_signals: dict
    behavioral_signals: dict
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class HealthResponse(BaseModel):
    status: str
    version: str
