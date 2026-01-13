# Invisible Banking Service

A secure REST API for banking operations built with FastAPI and SQLite.

## Features

- **User Management**: Registration, authentication, profile management
- **Account Management**: Create checking/savings/money market accounts
- **Transactions**: Deposits, withdrawals, and transfers
- **External Accounts**: Link external bank accounts for ACH transfers
- **Card Management**: Issue and manage debit/credit cards
- **Statements**: Generate account statements
- **Password Reset**: Forgot password functionality (dev mode logs reset link to console)

## Technology Stack

- **Framework**: FastAPI (Python 3.10+)
- **Database**: SQLite with SQLAlchemy ORM (async)
- **Authentication**: JWT tokens (access + refresh)
- **Password Hashing**: bcrypt via passlib
- **Testing**: pytest with pytest-asyncio

## Quick Start

### Prerequisites

- Python 3.10 or higher
- pip (Python package manager)

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd invisible_banking_service
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure environment variables:
```bash
cp .env.example .env
# Edit .env and set a secure SECRET_KEY
```

5. Run the application:
```bash
python -m app.main
# Or using uvicorn directly:
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

### API Documentation

- **Swagger UI**: http://localhost:8000/api/docs
- **ReDoc**: http://localhost:8000/api/redoc
- **OpenAPI JSON**: http://localhost:8000/api/openapi.json

## API Endpoints

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/auth/signup` | Register new user |
| POST | `/api/v1/auth/login` | Login and get tokens |
| POST | `/api/v1/auth/refresh` | Refresh access token |
| POST | `/api/v1/auth/forgot-password` | Request password reset link |
| POST | `/api/v1/auth/reset-password` | Reset password with token |

### Account Holders (Users)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/users/me` | Get current user profile |
| PUT | `/api/v1/users/me` | Update profile |
| POST | `/api/v1/users/me/change-password` | Change password |
| DELETE | `/api/v1/users/me` | Deactivate account |

### Accounts
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/accounts` | Create new account |
| GET | `/api/v1/accounts` | List all accounts |
| GET | `/api/v1/accounts/{id}` | Get account details |
| GET | `/api/v1/accounts/{id}/balance` | Get balance |
| PUT | `/api/v1/accounts/{id}` | Update account |
| POST | `/api/v1/accounts/{id}/freeze` | Freeze account |
| POST | `/api/v1/accounts/{id}/unfreeze` | Unfreeze account |
| POST | `/api/v1/accounts/{id}/close` | Close account |

### Transactions
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/transactions/deposit/{account_id}` | Make deposit |
| POST | `/api/v1/transactions/withdraw/{account_id}` | Make withdrawal |
| GET | `/api/v1/transactions/{id}` | Get transaction details |
| GET | `/api/v1/transactions/account/{account_id}` | List transactions |

### Money Transfer
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/transfers` | Transfer between accounts |

### Cards
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/cards` | Request new card |
| GET | `/api/v1/cards` | List all cards |
| GET | `/api/v1/cards/{id}` | Get card details |
| POST | `/api/v1/cards/{id}/activate` | Activate card |
| POST | `/api/v1/cards/{id}/block` | Block card |
| POST | `/api/v1/cards/{id}/unblock` | Unblock card |
| POST | `/api/v1/cards/{id}/change-pin` | Change PIN |
| PUT | `/api/v1/cards/{id}` | Update card settings |

### Statements
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/statements` | Generate statement |
| GET | `/api/v1/statements/{id}` | Get statement |
| GET | `/api/v1/statements/{id}/detail` | Get detailed statement |
| GET | `/api/v1/statements/account/{account_id}` | List statements |

## Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_auth.py

# Run with verbose output
pytest -v
```

## Project Structure

```
invisible_banking_service/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application
│   ├── config.py            # Configuration settings
│   ├── database.py          # Database setup
│   ├── models/              # SQLAlchemy models
│   │   ├── user.py
│   │   ├── account.py
│   │   ├── transaction.py
│   │   ├── card.py
│   │   └── statement.py
│   ├── schemas/             # Pydantic schemas
│   │   ├── auth.py
│   │   ├── user.py
│   │   ├── account.py
│   │   ├── transaction.py
│   │   ├── card.py
│   │   └── statement.py
│   ├── routers/             # API endpoints
│   │   ├── auth.py
│   │   ├── users.py
│   │   ├── accounts.py
│   │   ├── transactions.py
│   │   ├── transfers.py
│   │   ├── cards.py
│   │   └── statements.py
│   ├── services/            # Business logic
│   │   ├── auth.py
│   │   ├── user.py
│   │   ├── account.py
│   │   ├── transaction.py
│   │   ├── card.py
│   │   └── statement.py
│   └── utils/               # Utility functions
│       └── security.py
├── tests/                   # Test suite
├── docs/                    # Documentation
│   ├── SECURITY.md
│   ├── ROADMAP.md
│   └── AI_USAGE.md
├── requirements.txt
├── .env.example
└── README.md
```

## Example Usage

### Register a User
```bash
curl -X POST "http://localhost:8000/api/v1/auth/signup" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "SecurePass123!",
    "first_name": "John",
    "last_name": "Doe"
  }'
```

### Login
```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=user@example.com&password=SecurePass123!"
```

### Create an Account
```bash
curl -X POST "http://localhost:8000/api/v1/accounts" \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "account_type": "checking",
    "initial_deposit": "1000.00"
  }'
```

### Make a Transfer
```bash
curl -X POST "http://localhost:8000/api/v1/transfers" \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "from_account_id": 1,
    "to_account_number": "1234567890",
    "amount": "100.00",
    "description": "Payment for services"
  }'
```

## License

This project is created for assessment purposes.

## Contributing

This is an assessment project. For questions, please contact the repository owner.
