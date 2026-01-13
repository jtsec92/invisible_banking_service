"""Money Transfer endpoints."""
from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.transaction import TransferRequest, TransactionResponse
from app.services.transaction import TransactionService
from app.services.auth import AuthService
from app.models.user import User

router = APIRouter(prefix="/transfers", tags=["Money Transfer"])

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db)
) -> User:
    """Dependency to get current authenticated user."""
    auth_service = AuthService(db)
    return await auth_service.get_current_user(token)


class TransferResponse:
    """Response for transfer operation."""
    def __init__(self, outgoing: TransactionResponse, incoming: TransactionResponse):
        self.outgoing_transaction = outgoing
        self.incoming_transaction = incoming


@router.post("", response_model=TransactionResponse, status_code=status.HTTP_201_CREATED)
async def transfer_money(
    transfer_data: TransferRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Transfer money between accounts.

    - **from_account_id**: Source account ID (must belong to current user)
    - **to_account_number**: Destination account number
    - **amount**: Transfer amount (must be positive, cannot exceed source balance)
    - **description**: Optional transfer description

    Returns the outgoing transaction from the source account.
    """
    transaction_service = TransactionService(db)
    outgoing_txn, _ = await transaction_service.transfer(current_user.id, transfer_data)
    return outgoing_txn
