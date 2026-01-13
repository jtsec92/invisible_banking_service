"""Card database model."""
from datetime import datetime, date
from enum import Enum
from sqlalchemy import String, DateTime, Date, ForeignKey, Boolean, Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class CardType(str, Enum):
    """Types of bank cards."""
    DEBIT = "debit"
    CREDIT = "credit"


class CardStatus(str, Enum):
    """Card status."""
    ACTIVE = "active"
    INACTIVE = "inactive"
    BLOCKED = "blocked"
    EXPIRED = "expired"


class Card(Base):
    """Card model representing debit/credit cards."""

    __tablename__ = "cards"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    card_number_last_four: Mapped[str] = mapped_column(String(4), nullable=False)
    card_number_hash: Mapped[str] = mapped_column(String(255), nullable=False)  # Hashed full card number
    card_type: Mapped[CardType] = mapped_column(SQLEnum(CardType), nullable=False)
    expiry_date: Mapped[date] = mapped_column(Date, nullable=False)
    cvv_hash: Mapped[str] = mapped_column(String(255), nullable=False)  # Hashed CVV
    status: Mapped[CardStatus] = mapped_column(SQLEnum(CardStatus), default=CardStatus.ACTIVE)
    is_contactless: Mapped[bool] = mapped_column(Boolean, default=True)
    daily_limit: Mapped[int] = mapped_column(default=5000)
    pin_hash: Mapped[str] = mapped_column(String(255), nullable=False)  # Hashed PIN

    # Relationships
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    account_id: Mapped[int] = mapped_column(ForeignKey("accounts.id"), nullable=False)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    owner: Mapped["User"] = relationship("User", back_populates="cards")
    account: Mapped["Account"] = relationship("Account", back_populates="cards")
