"""External Account service."""
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi import HTTPException, status

from app.models.external_account import ExternalAccount, ExternalAccountStatus
from app.schemas.external_account import ExternalAccountCreate, ExternalAccountResponse


class ExternalAccountService:
    """Service for external account operations."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, user_id: int, account_data: ExternalAccountCreate) -> ExternalAccount:
        """Link a new external account for a user."""
        # Check for duplicate (same routing + account number for this user)
        existing = await self._find_duplicate(
            user_id, account_data.routing_number, account_data.account_number
        )
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="This external account is already linked"
            )

        external_account = ExternalAccount(
            nickname=account_data.nickname,
            bank_name=account_data.bank_name,
            routing_number=account_data.routing_number,
            account_number=account_data.account_number,
            account_type=account_data.account_type,
            owner_id=user_id
        )

        self.db.add(external_account)
        await self.db.commit()
        await self.db.refresh(external_account)

        return external_account

    async def _find_duplicate(
        self, user_id: int, routing_number: str, account_number: str
    ) -> Optional[ExternalAccount]:
        """Check if external account already exists for user."""
        result = await self.db.execute(
            select(ExternalAccount).where(
                ExternalAccount.owner_id == user_id,
                ExternalAccount.routing_number == routing_number,
                ExternalAccount.account_number == account_number
            )
        )
        return result.scalar_one_or_none()

    async def get_by_id(self, external_account_id: int, user_id: int) -> Optional[ExternalAccount]:
        """Get external account by ID, ensuring user ownership."""
        result = await self.db.execute(
            select(ExternalAccount).where(
                ExternalAccount.id == external_account_id,
                ExternalAccount.owner_id == user_id
            )
        )
        return result.scalar_one_or_none()

    async def get_user_external_accounts(self, user_id: int) -> list[ExternalAccount]:
        """Get all external accounts for a user."""
        result = await self.db.execute(
            select(ExternalAccount).where(
                ExternalAccount.owner_id == user_id,
                ExternalAccount.status == ExternalAccountStatus.ACTIVE
            )
        )
        return list(result.scalars().all())

    async def delete(self, external_account_id: int, user_id: int) -> bool:
        """Delete/unlink an external account."""
        external_account = await self.get_by_id(external_account_id, user_id)
        if not external_account:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="External account not found"
            )

        await self.db.delete(external_account)
        await self.db.commit()
        return True

    def to_response(self, external_account: ExternalAccount) -> ExternalAccountResponse:
        """Convert external account to response with masked account number."""
        # Mask account number, showing only last 4 digits
        masked = "****" + external_account.account_number[-4:]

        return ExternalAccountResponse(
            id=external_account.id,
            nickname=external_account.nickname,
            bank_name=external_account.bank_name,
            routing_number=external_account.routing_number,
            account_number_masked=masked,
            account_type=external_account.account_type,
            status=external_account.status,
            created_at=external_account.created_at
        )
