"""Account endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from app.database import get_db
from app.schemas.account import AccountCreate, AccountResponse, AccountUpdate, AccountBalanceResponse
from app.services.account import AccountService
from app.services.auth import AuthService
from app.models.user import User

router = APIRouter(prefix="/accounts", tags=["Accounts"])

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db)
) -> User:
    """Dependency to get current authenticated user."""
    auth_service = AuthService(db)
    return await auth_service.get_current_user(token)


@router.post("", response_model=AccountResponse, status_code=status.HTTP_201_CREATED)
async def create_account(
    account_data: AccountCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new bank account.

    - **account_type**: Type of account (checking, savings, money_market)
    - **currency**: Currency code (default: USD)
    - **initial_deposit**: Initial deposit amount (default: 0.00)
    """
    account_service = AccountService(db)
    return await account_service.create(current_user.id, account_data)


@router.get("", response_model=List[AccountResponse])
async def list_accounts(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    List all accounts for the current user.
    """
    account_service = AccountService(db)
    return await account_service.get_user_accounts(current_user.id)


@router.get("/{account_id}", response_model=AccountResponse)
async def get_account(
    account_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get account details by ID.
    """
    account_service = AccountService(db)
    account = await account_service.get_by_id(account_id, current_user.id)
    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found"
        )
    return account


@router.get("/{account_id}/balance", response_model=AccountBalanceResponse)
async def get_account_balance(
    account_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get current balance for an account.
    """
    account_service = AccountService(db)
    return await account_service.get_balance(account_id, current_user.id)


@router.put("/{account_id}", response_model=AccountResponse)
async def update_account(
    account_id: int,
    account_data: AccountUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Update account settings.
    """
    account_service = AccountService(db)
    return await account_service.update(account_id, current_user.id, account_data)


@router.post("/{account_id}/close", response_model=AccountResponse)
async def close_account(
    account_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Close an account. Account must have zero balance.
    """
    account_service = AccountService(db)
    return await account_service.close_account(account_id, current_user.id)


@router.post("/{account_id}/freeze", response_model=AccountResponse)
async def freeze_account(
    account_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Freeze an account to prevent transactions.
    """
    account_service = AccountService(db)
    return await account_service.freeze_account(account_id, current_user.id)


@router.post("/{account_id}/unfreeze", response_model=AccountResponse)
async def unfreeze_account(
    account_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Unfreeze a frozen account.
    """
    account_service = AccountService(db)
    return await account_service.unfreeze_account(account_id, current_user.id)
