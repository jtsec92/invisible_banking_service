"""Card schemas for request/response validation."""
from datetime import datetime, date
from pydantic import BaseModel, Field, field_validator
from typing import Optional
from app.models.card import CardType, CardStatus


class CardBase(BaseModel):
    """Base card schema."""
    card_type: CardType


class CardCreate(CardBase):
    """Schema for creating a new card."""
    account_id: int
    pin: str = Field(..., min_length=4, max_length=4)

    @field_validator("pin")
    @classmethod
    def validate_pin(cls, v: str) -> str:
        """Validate PIN is numeric."""
        if not v.isdigit():
            raise ValueError("PIN must contain only digits")
        return v


class CardUpdate(BaseModel):
    """Schema for updating card."""
    status: Optional[CardStatus] = None
    daily_limit: Optional[int] = Field(None, ge=0, le=50000)
    is_contactless: Optional[bool] = None


class CardResponse(BaseModel):
    """Schema for card response (masked)."""
    id: int
    card_number_last_four: str
    card_type: CardType
    expiry_date: date
    status: CardStatus
    is_contactless: bool
    daily_limit: int
    account_id: int
    owner_id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class CardActivateRequest(BaseModel):
    """Schema for card activation."""
    pin: str = Field(..., min_length=4, max_length=4)


class CardPinChangeRequest(BaseModel):
    """Schema for PIN change."""
    current_pin: str = Field(..., min_length=4, max_length=4)
    new_pin: str = Field(..., min_length=4, max_length=4)

    @field_validator("new_pin")
    @classmethod
    def validate_pin(cls, v: str) -> str:
        """Validate PIN is numeric."""
        if not v.isdigit():
            raise ValueError("PIN must contain only digits")
        return v
