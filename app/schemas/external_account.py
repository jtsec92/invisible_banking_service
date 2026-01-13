"""External Account schemas for request/response validation."""
from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field
from typing import Optional
from app.models.external_account import ExternalAccountType, ExternalAccountStatus


class ExternalAccountCreate(BaseModel):
    """Schema for creating/linking an external account."""
    nickname: str = Field(..., min_length=1, max_length=100)
    bank_name: str = Field(..., min_length=1, max_length=100)
    routing_number: str = Field(..., min_length=9, max_length=9, pattern=r'^\d{9}$')
    account_number: str = Field(..., min_length=4, max_length=20)
    account_type: ExternalAccountType


class ExternalAccountResponse(BaseModel):
    """Schema for external account response."""
    id: int
    nickname: str
    bank_name: str
    routing_number: str
    account_number_masked: str
    account_type: ExternalAccountType
    status: ExternalAccountStatus
    created_at: datetime

    model_config = {"from_attributes": True}


class ExternalTransferRequest(BaseModel):
    """Schema for external money transfer."""
    from_account_id: int
    to_external_account_id: int
    amount: Decimal = Field(..., gt=0, decimal_places=2)
    description: Optional[str] = Field(None, max_length=500)
