"""Security utility functions."""
import secrets
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from app.config import get_settings

settings = get_settings()

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash."""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Hash a password."""
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create a JWT access token."""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire, "type": "access"})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


def create_refresh_token(data: dict) -> str:
    """Create a JWT refresh token."""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire, "type": "refresh"})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


def decode_token(token: str) -> Optional[dict]:
    """Decode and validate a JWT token."""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except JWTError:
        return None


def generate_account_number() -> str:
    """Generate a unique account number."""
    # Format: 10 digits starting with bank code
    bank_code = "1234"
    random_part = "".join([str(secrets.randbelow(10)) for _ in range(6)])
    return f"{bank_code}{random_part}"


def generate_reference_number() -> str:
    """Generate a unique transaction reference number."""
    timestamp = datetime.utcnow().strftime("%Y%m%d%H%M%S")
    random_part = secrets.token_hex(4).upper()
    return f"TXN{timestamp}{random_part}"


def generate_card_number() -> tuple[str, str]:
    """
    Generate a card number.
    Returns: (full_card_number, last_four_digits)

    Note: In production, use a proper card number generator with Luhn check.
    """
    # Generate 16-digit card number (simplified - real would use Luhn algorithm)
    prefix = "4532"  # Visa-like prefix
    middle = "".join([str(secrets.randbelow(10)) for _ in range(11)])

    # Calculate Luhn check digit
    card_without_check = prefix + middle
    check_digit = _luhn_check_digit(card_without_check)

    full_number = card_without_check + str(check_digit)
    return full_number, full_number[-4:]


def _luhn_check_digit(card_number: str) -> int:
    """Calculate the Luhn check digit."""
    digits = [int(d) for d in card_number]
    odd_digits = digits[-1::-2]
    even_digits = digits[-2::-2]

    total = sum(odd_digits)
    for d in even_digits:
        total += sum(divmod(d * 2, 10))

    return (10 - (total % 10)) % 10


def generate_cvv() -> str:
    """Generate a 3-digit CVV."""
    return "".join([str(secrets.randbelow(10)) for _ in range(3)])


def generate_statement_number() -> str:
    """Generate a unique statement number."""
    timestamp = datetime.utcnow().strftime("%Y%m%d")
    random_part = secrets.token_hex(4).upper()
    return f"STMT{timestamp}{random_part}"
