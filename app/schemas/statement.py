"""Statement schemas for request/response validation."""
from datetime import datetime, date
from decimal import Decimal
from pydantic import BaseModel, Field, model_validator
from typing import Optional
from app.models.statement import StatementPeriod
from app.schemas.transaction import TransactionResponse


class StatementRequest(BaseModel):
    """Schema for requesting a statement."""
    account_id: int
    period_type: StatementPeriod = StatementPeriod.MONTHLY
    start_date: Optional[date] = None
    end_date: Optional[date] = None

    @model_validator(mode="after")
    def validate_dates(self):
        """Validate date range for custom period."""
        if self.period_type == StatementPeriod.CUSTOM:
            if not self.start_date or not self.end_date:
                raise ValueError("Custom period requires both start_date and end_date")
            if self.start_date > self.end_date:
                raise ValueError("start_date must be before end_date")
        return self


class StatementResponse(BaseModel):
    """Schema for statement response."""
    id: int
    statement_number: str
    period_type: StatementPeriod
    start_date: date
    end_date: date
    opening_balance: Decimal
    closing_balance: Decimal
    total_credits: Decimal
    total_debits: Decimal
    transaction_count: int
    account_id: int
    created_at: datetime

    model_config = {"from_attributes": True}


class StatementDetailResponse(StatementResponse):
    """Schema for detailed statement with transactions."""
    transactions: list[TransactionResponse] = Field(default_factory=list)
    account_number: str
    account_holder_name: str
