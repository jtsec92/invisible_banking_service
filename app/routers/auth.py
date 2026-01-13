"""Authentication endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.user import UserCreate, UserResponse, UserLogin
from app.schemas.auth import Token, RefreshTokenRequest, ForgotPasswordRequest, ForgotPasswordResponse, ResetPasswordRequest
from app.services.auth import AuthService

router = APIRouter(prefix="/auth", tags=["Authentication"])

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


@router.post("/signup", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def signup(user_data: UserCreate, db: AsyncSession = Depends(get_db)):
    """
    Register a new user account.

    - **email**: Valid email address (must be unique)
    - **password**: Minimum 8 characters, must include uppercase, lowercase, digit, and special character
    - **first_name**: User's first name
    - **last_name**: User's last name
    """
    auth_service = AuthService(db)
    user = await auth_service.register(user_data)
    return user


@router.post("/login", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: AsyncSession = Depends(get_db)):
    """
    Authenticate and receive access tokens.

    Uses OAuth2 password flow. Returns access_token and refresh_token.
    """
    auth_service = AuthService(db)
    credentials = UserLogin(email=form_data.username, password=form_data.password)
    tokens = await auth_service.login(credentials)
    return tokens


@router.post("/refresh", response_model=Token)
async def refresh_token(request: RefreshTokenRequest, db: AsyncSession = Depends(get_db)):
    """
    Refresh access token using refresh token.
    """
    auth_service = AuthService(db)
    tokens = await auth_service.refresh_tokens(request.refresh_token)
    return tokens


@router.post("/forgot-password", response_model=ForgotPasswordResponse)
async def forgot_password(request: ForgotPasswordRequest, req: Request, db: AsyncSession = Depends(get_db)):
    """
    Request a password reset link.

    In development mode, the reset link is printed to the server console.
    In production, this would send an email to the user.
    """
    # Get base URL from request
    base_url = f"{req.url.scheme}://{req.url.netloc}"
    auth_service = AuthService(db)
    message = await auth_service.forgot_password(request.email, base_url)
    return ForgotPasswordResponse(message=message)


@router.post("/reset-password", response_model=ForgotPasswordResponse)
async def reset_password(request: ResetPasswordRequest, db: AsyncSession = Depends(get_db)):
    """
    Reset password using a valid reset token.

    - **token**: The reset token from the reset link
    - **new_password**: New password (minimum 8 characters)
    """
    auth_service = AuthService(db)
    await auth_service.reset_password(request.token, request.new_password)
    return ForgotPasswordResponse(message="Password has been reset successfully. You can now log in with your new password.")
