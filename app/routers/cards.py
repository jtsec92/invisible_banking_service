"""Card management endpoints."""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.card import CardCreate, CardResponse, CardUpdate, CardActivateRequest, CardPinChangeRequest
from app.services.card import CardService
from app.services.auth import AuthService
from app.models.user import User

router = APIRouter(prefix="/cards", tags=["Cards"])

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db)
) -> User:
    """Dependency to get current authenticated user."""
    auth_service = AuthService(db)
    return await auth_service.get_current_user(token)


@router.post("", response_model=CardResponse, status_code=status.HTTP_201_CREATED)
async def create_card(
    card_data: CardCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Request a new card for an account.

    - **card_type**: Type of card (debit, credit)
    - **account_id**: Account to link the card to
    - **pin**: 4-digit PIN for the card

    Card is created in INACTIVE state and must be activated.
    """
    card_service = CardService(db)
    return await card_service.create(current_user.id, card_data)


@router.get("", response_model=List[CardResponse])
async def list_cards(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    List all cards for the current user.
    """
    card_service = CardService(db)
    return await card_service.get_user_cards(current_user.id)


@router.get("/{card_id}", response_model=CardResponse)
async def get_card(
    card_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get card details by ID.
    """
    card_service = CardService(db)
    card = await card_service.get_by_id(card_id, current_user.id)
    if not card:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Card not found"
        )
    return card


@router.get("/account/{account_id}", response_model=List[CardResponse])
async def list_account_cards(
    account_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    List all cards for a specific account.
    """
    card_service = CardService(db)
    return await card_service.get_account_cards(account_id, current_user.id)


@router.post("/{card_id}/activate", response_model=CardResponse)
async def activate_card(
    card_id: int,
    activation_data: CardActivateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Activate a new card using its PIN.
    """
    card_service = CardService(db)
    return await card_service.activate(card_id, current_user.id, activation_data.pin)


@router.post("/{card_id}/block", response_model=CardResponse)
async def block_card(
    card_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Block a card (e.g., if lost or stolen).
    """
    card_service = CardService(db)
    return await card_service.block(card_id, current_user.id)


@router.post("/{card_id}/unblock", response_model=CardResponse)
async def unblock_card(
    card_id: int,
    activation_data: CardActivateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Unblock a blocked card using its PIN.
    """
    card_service = CardService(db)
    return await card_service.unblock(card_id, current_user.id, activation_data.pin)


@router.post("/{card_id}/change-pin", status_code=status.HTTP_200_OK)
async def change_card_pin(
    card_id: int,
    pin_data: CardPinChangeRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Change the PIN for a card.
    """
    card_service = CardService(db)
    await card_service.change_pin(
        card_id, current_user.id, pin_data.current_pin, pin_data.new_pin
    )
    return {"message": "PIN changed successfully"}


@router.put("/{card_id}", response_model=CardResponse)
async def update_card(
    card_id: int,
    card_data: CardUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Update card settings (daily limit, contactless).
    """
    card_service = CardService(db)
    return await card_service.update(card_id, current_user.id, card_data)
