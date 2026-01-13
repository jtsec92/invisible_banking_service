"""Account service."""
from typing import Optional
from decimal import Decimal
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from fastapi import HTTPException, status

from app.models.account import Account, AccountStatus
from app.models.user import User
from app.schemas.account import AccountCreate, AccountUpdate, AccountBalanceResponse
from app.utils.security import generate_account_number


class AccountService:
    """Service for account operations."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, user_id: int, account_data: AccountCreate) -> Account:
        """Create a new account for a user."""
        # Generate unique account number
        account_number = generate_account_number()

        # Ensure uniqueness
        while await self._account_number_exists(account_number):
            account_number = generate_account_number()

        account = Account(
            account_number=account_number,
            account_type=account_data.account_type,
            balance=account_data.initial_deposit,
            currency=account_data.currency,
            owner_id=user_id
        )

        self.db.add(account)
        await self.db.commit()
        await self.db.refresh(account)

        return account

    async def _account_number_exists(self, account_number: str) -> bool:
        """Check if account number exists."""
        result = await self.db.execute(
            select(Account).where(Account.account_number == account_number)
        )
        return result.scalar_one_or_none() is not None

    async def get_by_id(self, account_id: int, user_id: int) -> Optional[Account]:
        """Get account by ID, ensuring user ownership."""
        result = await self.db.execute(
            select(Account).where(
                Account.id == account_id,
                Account.owner_id == user_id
            )
        )
        return result.scalar_one_or_none()

    async def get_by_account_number(self, account_number: str) -> Optional[Account]:
        """Get account by account number."""
        result = await self.db.execute(
            select(Account).where(Account.account_number == account_number)
        )
        return result.scalar_one_or_none()

    async def get_user_accounts(self, user_id: int) -> list[Account]:
        """Get all accounts for a user."""
        result = await self.db.execute(
            select(Account).where(Account.owner_id == user_id)
        )
        return list(result.scalars().all())

    async def get_balance(self, account_id: int, user_id: int) -> AccountBalanceResponse:
        """Get account balance."""
        account = await self.get_by_id(account_id, user_id)
        if not account:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Account not found"
            )

        return AccountBalanceResponse(
            account_number=account.account_number,
            balance=account.balance,
            currency=account.currency,
            available_balance=account.balance,  # Could factor in holds/pending
            as_of=datetime.utcnow()
        )

    async def update(self, account_id: int, user_id: int, account_data: AccountUpdate) -> Account:
        """Update account details."""
        account = await self.get_by_id(account_id, user_id)
        if not account:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Account not found"
            )

        update_data = account_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(account, field, value)

        await self.db.commit()
        await self.db.refresh(account)

        return account

    async def update_balance(self, account_id: int, amount: Decimal) -> Account:
        """Update account balance (internal use)."""
        result = await self.db.execute(
            select(Account).where(Account.id == account_id)
        )
        account = result.scalar_one_or_none()

        if not account:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Account not found"
            )

        new_balance = account.balance + amount
        if new_balance < 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Insufficient funds"
            )

        account.balance = new_balance
        await self.db.commit()
        await self.db.refresh(account)

        return account

    async def close_account(self, account_id: int, user_id: int) -> Account:
        """Close an account."""
        account = await self.get_by_id(account_id, user_id)
        if not account:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Account not found"
            )

        if account.balance != Decimal("0.00"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Account must have zero balance before closing"
            )

        account.status = AccountStatus.CLOSED
        await self.db.commit()
        await self.db.refresh(account)

        return account

    async def freeze_account(self, account_id: int, user_id: int) -> Account:
        """Freeze an account."""
        account = await self.get_by_id(account_id, user_id)
        if not account:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Account not found"
            )

        account.status = AccountStatus.FROZEN
        await self.db.commit()
        await self.db.refresh(account)

        return account

    async def unfreeze_account(self, account_id: int, user_id: int) -> Account:
        """Unfreeze an account."""
        account = await self.get_by_id(account_id, user_id)
        if not account:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Account not found"
            )

        if account.status != AccountStatus.FROZEN:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Account is not frozen"
            )

        account.status = AccountStatus.ACTIVE
        await self.db.commit()
        await self.db.refresh(account)

        return account
