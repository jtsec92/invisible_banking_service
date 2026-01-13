"""External Account endpoints."""
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from app.database import get_db
from app.schemas.external_account import (
    ExternalAccountCreate,
    ExternalAccountResponse,
    ExternalTransferRequest
)
from app.schemas.transaction import TransactionResponse
from app.services.external_account import ExternalAccountService
from app.services.transaction import TransactionService
from app.services.account import AccountService
from app.services.auth import AuthService
from app.models.user import User
from app.models.account import AccountStatus
from app.models.transaction import Transaction, TransactionType, TransactionStatus
from app.utils.security import generate_reference_number

router = APIRouter(prefix="/external-accounts", tags=["External Accounts"])

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db)
) -> User:
    """Dependency to get current authenticated user."""
    auth_service = AuthService(db)
    return await auth_service.get_current_user(token)


@router.post("", response_model=ExternalAccountResponse, status_code=status.HTTP_201_CREATED)
async def link_external_account(
    account_data: ExternalAccountCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Link a new external bank account.

    - **nickname**: Friendly name for the account (e.g., "My Chase Checking")
    - **bank_name**: Name of the external bank
    - **routing_number**: 9-digit ABA routing number
    - **account_number**: External account number
    - **account_type**: Type of account (checking or savings)
    """
    service = ExternalAccountService(db)
    external_account = await service.create(current_user.id, account_data)
    return service.to_response(external_account)


@router.get("", response_model=List[ExternalAccountResponse])
async def list_external_accounts(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    List all linked external accounts for the current user.
    """
    service = ExternalAccountService(db)
    accounts = await service.get_user_external_accounts(current_user.id)
    return [service.to_response(acc) for acc in accounts]


@router.get("/{external_account_id}", response_model=ExternalAccountResponse)
async def get_external_account(
    external_account_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get a specific linked external account.
    """
    service = ExternalAccountService(db)
    external_account = await service.get_by_id(external_account_id, current_user.id)
    if not external_account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="External account not found"
        )
    return service.to_response(external_account)


@router.delete("/{external_account_id}", status_code=status.HTTP_204_NO_CONTENT)
async def unlink_external_account(
    external_account_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Unlink/remove an external account.
    """
    service = ExternalAccountService(db)
    await service.delete(external_account_id, current_user.id)


@router.post("/transfer", response_model=TransactionResponse, status_code=status.HTTP_201_CREATED)
async def transfer_to_external(
    transfer_data: ExternalTransferRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Transfer money to a linked external account.

    - **from_account_id**: Source account ID (must belong to current user)
    - **to_external_account_id**: Linked external account ID
    - **amount**: Transfer amount
    - **description**: Optional transfer description

    Note: External transfers are recorded as pending and would typically
    be processed via ACH (1-3 business days in real banking).
    """
    # Validate source account
    account_service = AccountService(db)
    source_account = await account_service.get_by_id(transfer_data.from_account_id, current_user.id)

    if not source_account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Source account not found"
        )

    if source_account.status != AccountStatus.ACTIVE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Source account is not active"
        )

    if source_account.balance < transfer_data.amount:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Insufficient funds"
        )

    # Validate external account
    external_service = ExternalAccountService(db)
    external_account = await external_service.get_by_id(
        transfer_data.to_external_account_id, current_user.id
    )

    if not external_account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="External account not found"
        )

    # Deduct from source account
    source_account.balance -= transfer_data.amount
    new_balance = source_account.balance

    # Create outgoing transaction (marked as pending for external transfer)
    description = transfer_data.description or f"External transfer to {external_account.nickname}"
    transaction = Transaction(
        reference_number=generate_reference_number(),
        transaction_type=TransactionType.TRANSFER_OUT,
        amount=transfer_data.amount,
        currency=source_account.currency,
        description=description,
        status=TransactionStatus.PENDING,  # External transfers are pending
        balance_after=new_balance,
        account_id=source_account.id,
        related_account_id=None  # External account, not internal
    )

    db.add(transaction)
    await db.commit()
    await db.refresh(transaction)

    return transaction
