"""Card service."""
from typing import Optional
from datetime import date
from dateutil.relativedelta import relativedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi import HTTPException, status

from app.models.card import Card, CardStatus
from app.models.account import Account, AccountStatus
from app.schemas.card import CardCreate, CardUpdate
from app.utils.security import generate_card_number, generate_cvv, get_password_hash, verify_password


class CardService:
    """Service for card operations."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, user_id: int, card_data: CardCreate) -> Card:
        """Create a new card."""
        # Verify account ownership
        account = await self._get_user_account(card_data.account_id, user_id)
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

        # Generate card details
        card_number, last_four = generate_card_number()
        cvv = generate_cvv()

        # Set expiry date (3 years from now)
        expiry = date.today() + relativedelta(years=3)

        card = Card(
            card_number_last_four=last_four,
            card_number_hash=get_password_hash(card_number),
            card_type=card_data.card_type,
            expiry_date=expiry,
            cvv_hash=get_password_hash(cvv),
            pin_hash=get_password_hash(card_data.pin),
            owner_id=user_id,
            account_id=card_data.account_id,
            status=CardStatus.INACTIVE  # Requires activation
        )

        self.db.add(card)
        await self.db.commit()
        await self.db.refresh(card)

        # Return card with temporary access to full details (in real app, send securely)
        return card

    async def get_by_id(self, card_id: int, user_id: int) -> Optional[Card]:
        """Get card by ID."""
        result = await self.db.execute(
            select(Card).where(
                Card.id == card_id,
                Card.owner_id == user_id
            )
        )
        return result.scalar_one_or_none()

    async def get_user_cards(self, user_id: int) -> list[Card]:
        """Get all cards for a user."""
        result = await self.db.execute(
            select(Card).where(Card.owner_id == user_id)
        )
        return list(result.scalars().all())

    async def get_account_cards(self, account_id: int, user_id: int) -> list[Card]:
        """Get all cards for an account."""
        # Verify account ownership
        account = await self._get_user_account(account_id, user_id)
        if not account:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Account not found"
            )

        result = await self.db.execute(
            select(Card).where(Card.account_id == account_id)
        )
        return list(result.scalars().all())

    async def activate(self, card_id: int, user_id: int, pin: str) -> Card:
        """Activate a card."""
        card = await self.get_by_id(card_id, user_id)
        if not card:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Card not found"
            )

        if card.status != CardStatus.INACTIVE:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Card is not in inactive state"
            )

        if not verify_password(pin, card.pin_hash):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid PIN"
            )

        card.status = CardStatus.ACTIVE
        await self.db.commit()
        await self.db.refresh(card)

        return card

    async def block(self, card_id: int, user_id: int) -> Card:
        """Block a card."""
        card = await self.get_by_id(card_id, user_id)
        if not card:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Card not found"
            )

        card.status = CardStatus.BLOCKED
        await self.db.commit()
        await self.db.refresh(card)

        return card

    async def unblock(self, card_id: int, user_id: int, pin: str) -> Card:
        """Unblock a card."""
        card = await self.get_by_id(card_id, user_id)
        if not card:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Card not found"
            )

        if card.status != CardStatus.BLOCKED:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Card is not blocked"
            )

        if not verify_password(pin, card.pin_hash):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid PIN"
            )

        card.status = CardStatus.ACTIVE
        await self.db.commit()
        await self.db.refresh(card)

        return card

    async def change_pin(self, card_id: int, user_id: int, current_pin: str, new_pin: str) -> bool:
        """Change card PIN."""
        card = await self.get_by_id(card_id, user_id)
        if not card:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Card not found"
            )

        if not verify_password(current_pin, card.pin_hash):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid current PIN"
            )

        card.pin_hash = get_password_hash(new_pin)
        await self.db.commit()

        return True

    async def update(self, card_id: int, user_id: int, card_data: CardUpdate) -> Card:
        """Update card settings."""
        card = await self.get_by_id(card_id, user_id)
        if not card:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Card not found"
            )

        update_data = card_data.model_dump(exclude_unset=True)

        # Don't allow status change through this endpoint
        if "status" in update_data:
            del update_data["status"]

        for field, value in update_data.items():
            setattr(card, field, value)

        await self.db.commit()
        await self.db.refresh(card)

        return card

    async def _get_user_account(self, account_id: int, user_id: int) -> Optional[Account]:
        """Get account with ownership check."""
        result = await self.db.execute(
            select(Account).where(
                Account.id == account_id,
                Account.owner_id == user_id
            )
        )
        return result.scalar_one_or_none()
