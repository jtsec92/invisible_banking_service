"""External Account database model for linked accounts at other banks."""
from datetime import datetime
from enum import Enum
from sqlalchemy import String, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class ExternalAccountType(str, Enum):
    """Types of external bank accounts."""
    CHECKING = "checking"
    SAVINGS = "savings"


class ExternalAccountStatus(str, Enum):
    """External account status."""
    ACTIVE = "active"
    INACTIVE = "inactive"


class ExternalAccount(Base):
    """External account model for linked accounts at other financial institutions."""

    __tablename__ = "external_accounts"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    nickname: Mapped[str] = mapped_column(String(100), nullable=False)
    bank_name: Mapped[str] = mapped_column(String(100), nullable=False)
    routing_number: Mapped[str] = mapped_column(String(9), nullable=False)
    account_number: Mapped[str] = mapped_column(String(20), nullable=False)
    account_type: Mapped[ExternalAccountType] = mapped_column(SQLEnum(ExternalAccountType), nullable=False)
    status: Mapped[ExternalAccountStatus] = mapped_column(SQLEnum(ExternalAccountStatus), default=ExternalAccountStatus.ACTIVE)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    owner: Mapped["User"] = relationship("User", back_populates="external_accounts")
