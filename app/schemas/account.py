"""Account schemas for request/response validation."""
from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field
from typing import Optional
from app.models.account import AccountType, AccountStatus


class AccountBase(BaseModel):
    """Base account schema."""
    account_type: AccountType
    currency: str = Field(default="USD", max_length=3)


class AccountCreate(AccountBase):
    """Schema for creating a new account."""
    initial_deposit: Decimal = Field(default=Decimal("0.00"), ge=0)


class AccountUpdate(BaseModel):
    """Schema for updating account."""
    status: Optional[AccountStatus] = None


class AccountResponse(BaseModel):
    """Schema for account response."""
    id: int
    account_number: str
    account_type: AccountType
    balance: Decimal
    currency: str
    status: AccountStatus
    owner_id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class AccountBalanceResponse(BaseModel):
    """Schema for balance inquiry response."""
    account_number: str
    balance: Decimal
    currency: str
    available_balance: Decimal
    as_of: datetime
