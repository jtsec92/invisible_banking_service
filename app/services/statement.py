"""Statement service."""
from typing import Optional
from decimal import Decimal
from datetime import date, datetime
from dateutil.relativedelta import relativedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from sqlalchemy.orm import selectinload
from fastapi import HTTPException, status

from app.models.statement import Statement, StatementPeriod
from app.models.account import Account
from app.models.transaction import Transaction
from app.models.user import User
from app.schemas.statement import StatementRequest, StatementResponse, StatementDetailResponse
from app.schemas.transaction import TransactionResponse
from app.utils.security import generate_statement_number


class StatementService:
    """Service for statement operations."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def generate(self, user_id: int, request: StatementRequest) -> Statement:
        """Generate a statement for an account."""
        # Verify account ownership
        account = await self._get_user_account(request.account_id, user_id)
        if not account:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Account not found"
            )

        # Determine date range
        start_date, end_date = self._get_date_range(
            request.period_type,
            request.start_date,
            request.end_date
        )

        # Get transactions in date range
        transactions = await self._get_transactions_in_range(
            request.account_id, start_date, end_date
        )

        # Calculate totals
        total_credits = Decimal("0.00")
        total_debits = Decimal("0.00")

        for txn in transactions:
            if txn.transaction_type.value in ["deposit", "transfer_in", "interest", "refund"]:
                total_credits += txn.amount
            else:
                total_debits += txn.amount

        # Get opening balance (balance at start_date)
        opening_balance = await self._get_balance_at_date(request.account_id, start_date)

        # Closing balance
        closing_balance = opening_balance + total_credits - total_debits

        # Create statement
        statement = Statement(
            statement_number=generate_statement_number(),
            period_type=request.period_type,
            start_date=start_date,
            end_date=end_date,
            opening_balance=opening_balance,
            closing_balance=closing_balance,
            total_credits=total_credits,
            total_debits=total_debits,
            transaction_count=len(transactions),
            account_id=request.account_id
        )

        self.db.add(statement)
        await self.db.commit()
        await self.db.refresh(statement)

        return statement

    async def get_by_id(self, statement_id: int, user_id: int) -> Optional[Statement]:
        """Get statement by ID."""
        result = await self.db.execute(
            select(Statement)
            .join(Account)
            .where(
                Statement.id == statement_id,
                Account.owner_id == user_id
            )
        )
        return result.scalar_one_or_none()

    async def get_detail(self, statement_id: int, user_id: int) -> StatementDetailResponse:
        """Get detailed statement with transactions."""
        statement = await self.get_by_id(statement_id, user_id)
        if not statement:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Statement not found"
            )

        # Get account and user info
        account_result = await self.db.execute(
            select(Account).options(selectinload(Account.owner))
            .where(Account.id == statement.account_id)
        )
        account = account_result.scalar_one()

        # Get transactions
        transactions = await self._get_transactions_in_range(
            statement.account_id,
            statement.start_date,
            statement.end_date
        )

        return StatementDetailResponse(
            id=statement.id,
            statement_number=statement.statement_number,
            period_type=statement.period_type,
            start_date=statement.start_date,
            end_date=statement.end_date,
            opening_balance=statement.opening_balance,
            closing_balance=statement.closing_balance,
            total_credits=statement.total_credits,
            total_debits=statement.total_debits,
            transaction_count=statement.transaction_count,
            account_id=statement.account_id,
            created_at=statement.created_at,
            transactions=[TransactionResponse.model_validate(t) for t in transactions],
            account_number=account.account_number,
            account_holder_name=f"{account.owner.first_name} {account.owner.last_name}"
        )

    async def get_account_statements(self, account_id: int, user_id: int) -> list[Statement]:
        """Get all statements for an account."""
        # Verify account ownership
        account = await self._get_user_account(account_id, user_id)
        if not account:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Account not found"
            )

        result = await self.db.execute(
            select(Statement)
            .where(Statement.account_id == account_id)
            .order_by(Statement.created_at.desc())
        )
        return list(result.scalars().all())

    def _get_date_range(
        self,
        period_type: StatementPeriod,
        start_date: Optional[date],
        end_date: Optional[date]
    ) -> tuple[date, date]:
        """Calculate date range based on period type."""
        today = date.today()

        if period_type == StatementPeriod.CUSTOM:
            return start_date, end_date
        elif period_type == StatementPeriod.MONTHLY:
            # Previous month
            first_of_month = today.replace(day=1)
            end = first_of_month - relativedelta(days=1)
            start = end.replace(day=1)
            return start, end
        elif period_type == StatementPeriod.QUARTERLY:
            # Previous quarter
            current_quarter = (today.month - 1) // 3
            if current_quarter == 0:
                start = date(today.year - 1, 10, 1)
                end = date(today.year - 1, 12, 31)
            else:
                start_month = (current_quarter - 1) * 3 + 1
                start = date(today.year, start_month, 1)
                end = start + relativedelta(months=3) - relativedelta(days=1)
            return start, end
        elif period_type == StatementPeriod.ANNUAL:
            # Previous year
            start = date(today.year - 1, 1, 1)
            end = date(today.year - 1, 12, 31)
            return start, end

        return today - relativedelta(months=1), today

    async def _get_transactions_in_range(
        self,
        account_id: int,
        start_date: date,
        end_date: date
    ) -> list[Transaction]:
        """Get transactions within a date range."""
        start_datetime = datetime.combine(start_date, datetime.min.time())
        end_datetime = datetime.combine(end_date, datetime.max.time())

        result = await self.db.execute(
            select(Transaction)
            .where(
                Transaction.account_id == account_id,
                Transaction.created_at >= start_datetime,
                Transaction.created_at <= end_datetime
            )
            .order_by(Transaction.created_at)
        )
        return list(result.scalars().all())

    async def _get_balance_at_date(self, account_id: int, target_date: date) -> Decimal:
        """Get account balance at a specific date."""
        # Get current balance
        account_result = await self.db.execute(
            select(Account).where(Account.id == account_id)
        )
        account = account_result.scalar_one()

        # Get all transactions after target_date
        target_datetime = datetime.combine(target_date, datetime.min.time())

        result = await self.db.execute(
            select(Transaction)
            .where(
                Transaction.account_id == account_id,
                Transaction.created_at >= target_datetime
            )
        )
        transactions = list(result.scalars().all())

        # Calculate balance at target date by reversing transactions
        balance = account.balance
        for txn in transactions:
            if txn.transaction_type.value in ["deposit", "transfer_in", "interest", "refund"]:
                balance -= txn.amount
            else:
                balance += txn.amount

        return balance

    async def _get_user_account(self, account_id: int, user_id: int) -> Optional[Account]:
        """Get account with ownership check."""
        result = await self.db.execute(
            select(Account).where(
                Account.id == account_id,
                Account.owner_id == user_id
            )
        )
        return result.scalar_one_or_none()
