"""Transaction schemas for request/response validation."""
from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field
from typing import Optional
from app.models.transaction import TransactionType, TransactionStatus


class TransactionBase(BaseModel):
    """Base transaction schema."""
    amount: Decimal = Field(..., gt=0, decimal_places=2)
    description: Optional[str] = Field(None, max_length=500)


class TransactionCreate(TransactionBase):
    """Schema for creating a transaction (deposit/withdrawal)."""
    transaction_type: TransactionType


class TransferRequest(BaseModel):
    """Schema for money transfer between accounts."""
    from_account_id: int
    to_account_number: str = Field(..., min_length=10, max_length=20)
    amount: Decimal = Field(..., gt=0, decimal_places=2)
    description: Optional[str] = Field(None, max_length=500)


class TransactionResponse(BaseModel):
    """Schema for transaction response."""
    id: int
    reference_number: str
    transaction_type: TransactionType
    amount: Decimal
    currency: str
    description: Optional[str]
    status: TransactionStatus
    balance_after: Decimal
    account_id: int
    related_account_id: Optional[int]
    created_at: datetime

    model_config = {"from_attributes": True}


class TransactionListResponse(BaseModel):
    """Schema for paginated transaction list."""
    transactions: list[TransactionResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
