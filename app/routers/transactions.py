"""Transaction endpoints."""
from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.transaction import TransactionResponse, TransactionListResponse, TransactionBase
from app.services.transaction import TransactionService
from app.services.auth import AuthService
from app.models.user import User

router = APIRouter(prefix="/transactions", tags=["Transactions"])

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db)
) -> User:
    """Dependency to get current authenticated user."""
    auth_service = AuthService(db)
    return await auth_service.get_current_user(token)


@router.post("/deposit/{account_id}", response_model=TransactionResponse, status_code=status.HTTP_201_CREATED)
async def deposit(
    account_id: int,
    transaction_data: TransactionBase,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Make a deposit to an account.

    - **account_id**: Target account ID
    - **amount**: Deposit amount (must be positive)
    - **description**: Optional transaction description
    """
    transaction_service = TransactionService(db)
    return await transaction_service.deposit(account_id, current_user.id, transaction_data.amount, transaction_data.description)


@router.post("/withdraw/{account_id}", response_model=TransactionResponse, status_code=status.HTTP_201_CREATED)
async def withdraw(
    account_id: int,
    transaction_data: TransactionBase,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Make a withdrawal from an account.

    - **account_id**: Source account ID
    - **amount**: Withdrawal amount (must be positive, cannot exceed balance)
    - **description**: Optional transaction description
    """
    transaction_service = TransactionService(db)
    return await transaction_service.withdraw(account_id, current_user.id, transaction_data.amount, transaction_data.description)


@router.get("/{transaction_id}", response_model=TransactionResponse)
async def get_transaction(
    transaction_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get transaction details by ID.
    """
    transaction_service = TransactionService(db)
    transaction = await transaction_service.get_transaction(transaction_id, current_user.id)
    if not transaction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found"
        )
    return transaction


@router.get("/account/{account_id}", response_model=TransactionListResponse)
async def list_account_transactions(
    account_id: int,
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    start_date: Optional[datetime] = Query(None, description="Filter from date"),
    end_date: Optional[datetime] = Query(None, description="Filter to date"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    List transactions for an account with pagination.

    - **account_id**: Account ID
    - **page**: Page number (default: 1)
    - **page_size**: Items per page (default: 20, max: 100)
    - **start_date**: Filter transactions from this date
    - **end_date**: Filter transactions until this date
    """
    transaction_service = TransactionService(db)
    return await transaction_service.get_account_transactions(
        account_id, current_user.id, page, page_size, start_date, end_date
    )
