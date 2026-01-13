"""Statement endpoints."""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.statement import StatementRequest, StatementResponse, StatementDetailResponse
from app.services.statement import StatementService
from app.services.auth import AuthService
from app.models.user import User

router = APIRouter(prefix="/statements", tags=["Statements"])

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db)
) -> User:
    """Dependency to get current authenticated user."""
    auth_service = AuthService(db)
    return await auth_service.get_current_user(token)


@router.post("", response_model=StatementResponse, status_code=status.HTTP_201_CREATED)
async def generate_statement(
    statement_data: StatementRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Generate a new statement for an account.

    - **account_id**: Account to generate statement for
    - **period_type**: Statement period (monthly, quarterly, annual, custom)
    - **start_date**: Required for custom period
    - **end_date**: Required for custom period
    """
    statement_service = StatementService(db)
    return await statement_service.generate(current_user.id, statement_data)


@router.get("/{statement_id}", response_model=StatementResponse)
async def get_statement(
    statement_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get statement summary by ID.
    """
    statement_service = StatementService(db)
    statement = await statement_service.get_by_id(statement_id, current_user.id)
    if not statement:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Statement not found"
        )
    return statement


@router.get("/{statement_id}/detail", response_model=StatementDetailResponse)
async def get_statement_detail(
    statement_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get detailed statement with all transactions.
    """
    statement_service = StatementService(db)
    return await statement_service.get_detail(statement_id, current_user.id)


@router.get("/account/{account_id}", response_model=List[StatementResponse])
async def list_account_statements(
    account_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    List all statements for an account.
    """
    statement_service = StatementService(db)
    return await statement_service.get_account_statements(account_id, current_user.id)
