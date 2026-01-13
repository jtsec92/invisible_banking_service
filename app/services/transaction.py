"""Transaction service."""
from typing import Optional
from decimal import Decimal
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from fastapi import HTTPException, status

from app.models.transaction import Transaction, TransactionType, TransactionStatus
from app.models.account import Account, AccountStatus
from app.schemas.transaction import TransactionCreate, TransferRequest, TransactionListResponse, TransactionResponse
from app.utils.security import generate_reference_number


class TransactionService:
    """Service for transaction operations."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def deposit(self, account_id: int, user_id: int, amount: Decimal, description: Optional[str] = None) -> Transaction:
        """Make a deposit to an account."""
        account = await self._get_and_validate_account(account_id, user_id)

        new_balance = account.balance + amount
        account.balance = new_balance

        transaction = Transaction(
            reference_number=generate_reference_number(),
            transaction_type=TransactionType.DEPOSIT,
            amount=amount,
            currency=account.currency,
            description=description or "Deposit",
            status=TransactionStatus.COMPLETED,
            balance_after=new_balance,
            account_id=account_id
        )

        self.db.add(transaction)
        await self.db.commit()
        await self.db.refresh(transaction)

        return transaction

    async def withdraw(self, account_id: int, user_id: int, amount: Decimal, description: Optional[str] = None) -> Transaction:
        """Make a withdrawal from an account."""
        account = await self._get_and_validate_account(account_id, user_id)

        if account.balance < amount:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Insufficient funds"
            )

        new_balance = account.balance - amount
        account.balance = new_balance

        transaction = Transaction(
            reference_number=generate_reference_number(),
            transaction_type=TransactionType.WITHDRAWAL,
            amount=amount,
            currency=account.currency,
            description=description or "Withdrawal",
            status=TransactionStatus.COMPLETED,
            balance_after=new_balance,
            account_id=account_id
        )

        self.db.add(transaction)
        await self.db.commit()
        await self.db.refresh(transaction)

        return transaction

    async def transfer(self, user_id: int, transfer_data: TransferRequest) -> tuple[Transaction, Transaction]:
        """Transfer money between accounts."""
        # Get source account
        source_account = await self._get_and_validate_account(
            transfer_data.from_account_id, user_id
        )

        # Get destination account
        result = await self.db.execute(
            select(Account).where(Account.account_number == transfer_data.to_account_number)
        )
        dest_account = result.scalar_one_or_none()

        if not dest_account:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Destination account not found"
            )

        if dest_account.status != AccountStatus.ACTIVE:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Destination account is not active"
            )

        if source_account.id == dest_account.id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot transfer to the same account"
            )

        if source_account.balance < transfer_data.amount:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Insufficient funds"
            )

        # Update balances
        source_new_balance = source_account.balance - transfer_data.amount
        dest_new_balance = dest_account.balance + transfer_data.amount

        source_account.balance = source_new_balance
        dest_account.balance = dest_new_balance

        # Create outgoing transaction
        outgoing_txn = Transaction(
            reference_number=generate_reference_number(),
            transaction_type=TransactionType.TRANSFER_OUT,
            amount=transfer_data.amount,
            currency=source_account.currency,
            description=transfer_data.description or f"Transfer to {transfer_data.to_account_number}",
            status=TransactionStatus.COMPLETED,
            balance_after=source_new_balance,
            account_id=source_account.id,
            related_account_id=dest_account.id
        )

        # Create incoming transaction
        incoming_txn = Transaction(
            reference_number=generate_reference_number(),
            transaction_type=TransactionType.TRANSFER_IN,
            amount=transfer_data.amount,
            currency=dest_account.currency,
            description=transfer_data.description or f"Transfer from {source_account.account_number}",
            status=TransactionStatus.COMPLETED,
            balance_after=dest_new_balance,
            account_id=dest_account.id,
            related_account_id=source_account.id
        )

        self.db.add(outgoing_txn)
        self.db.add(incoming_txn)
        await self.db.commit()
        await self.db.refresh(outgoing_txn)
        await self.db.refresh(incoming_txn)

        return outgoing_txn, incoming_txn

    async def get_transaction(self, transaction_id: int, user_id: int) -> Optional[Transaction]:
        """Get a transaction by ID."""
        result = await self.db.execute(
            select(Transaction)
            .join(Account)
            .where(
                Transaction.id == transaction_id,
                Account.owner_id == user_id
            )
        )
        return result.scalar_one_or_none()

    async def get_account_transactions(
        self,
        account_id: int,
        user_id: int,
        page: int = 1,
        page_size: int = 20,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> TransactionListResponse:
        """Get paginated transactions for an account."""
        # Verify account ownership
        account_result = await self.db.execute(
            select(Account).where(
                Account.id == account_id,
                Account.owner_id == user_id
            )
        )
        if not account_result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Account not found"
            )

        # Build query
        query = select(Transaction).where(Transaction.account_id == account_id)

        if start_date:
            query = query.where(Transaction.created_at >= start_date)
        if end_date:
            query = query.where(Transaction.created_at <= end_date)

        # Get total count
        count_query = select(Transaction).where(Transaction.account_id == account_id)
        if start_date:
            count_query = count_query.where(Transaction.created_at >= start_date)
        if end_date:
            count_query = count_query.where(Transaction.created_at <= end_date)

        count_result = await self.db.execute(count_query)
        total = len(list(count_result.scalars().all()))

        # Get paginated results
        offset = (page - 1) * page_size
        query = query.order_by(Transaction.created_at.desc()).offset(offset).limit(page_size)

        result = await self.db.execute(query)
        transactions = list(result.scalars().all())

        total_pages = (total + page_size - 1) // page_size

        return TransactionListResponse(
            transactions=[TransactionResponse.model_validate(t) for t in transactions],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages
        )

    async def _get_and_validate_account(self, account_id: int, user_id: int) -> Account:
        """Get and validate an account for transactions."""
        result = await self.db.execute(
            select(Account).where(
                Account.id == account_id,
                Account.owner_id == user_id
            )
        )
        account = result.scalar_one_or_none()

        if not account:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Account not found"
            )

        if account.status != AccountStatus.ACTIVE:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Account is not active"
            )

        return account
