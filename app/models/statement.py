"""Statement database model."""
from datetime import datetime, date
from decimal import Decimal
from enum import Enum
from sqlalchemy import String, DateTime, Date, ForeignKey, Numeric, Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class StatementPeriod(str, Enum):
    """Statement period types."""
    MONTHLY = "monthly"
    QUARTERLY = "quarterly"
    ANNUAL = "annual"
    CUSTOM = "custom"


class Statement(Base):
    """Statement model representing account statements."""

    __tablename__ = "statements"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    statement_number: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    period_type: Mapped[StatementPeriod] = mapped_column(SQLEnum(StatementPeriod), nullable=False)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)
    opening_balance: Mapped[Decimal] = mapped_column(Numeric(15, 2), nullable=False)
    closing_balance: Mapped[Decimal] = mapped_column(Numeric(15, 2), nullable=False)
    total_credits: Mapped[Decimal] = mapped_column(Numeric(15, 2), default=Decimal("0.00"))
    total_debits: Mapped[Decimal] = mapped_column(Numeric(15, 2), default=Decimal("0.00"))
    transaction_count: Mapped[int] = mapped_column(default=0)

    # Foreign keys
    account_id: Mapped[int] = mapped_column(ForeignKey("accounts.id"), nullable=False)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # Relationships
    account: Mapped["Account"] = relationship("Account", back_populates="statements")
