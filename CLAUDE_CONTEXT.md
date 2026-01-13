# Claude Context - Invisible Banking Service

> This file preserves context for future Claude sessions. Read this first when resuming work.

## Project Overview

A REST banking service built for the FDE Tech Assessment (see `FDE_Tech_Assessment.pdf`). The project uses AI-driven development with Claude Code.

## Technology Stack

- **Backend**: FastAPI (Python 3.12+)
- **Database**: SQLite with SQLAlchemy (async)
- **Auth**: JWT tokens (access + refresh)
- **Frontend**: Vanilla HTML/CSS/JS (single-page app)
- **Testing**: pytest + pytest-asyncio

## Project Status: COMPLETE

All requirements from the assessment have been implemented:

### Core Components (All Done)
- [x] Signing up (`/api/v1/auth/signup`)
- [x] Authentication (`/api/v1/auth/login`, `/api/v1/auth/refresh`)
- [x] Account Holders (`/api/v1/users/me`)
- [x] Accounts (`/api/v1/accounts`)
- [x] Transactions (`/api/v1/transactions`)
- [x] Money Transfer (`/api/v1/transfers`)
- [x] Cards (`/api/v1/cards`)
- [x] Statements (`/api/v1/statements`)

### Deliverables (All Done)
- [x] Source code organized in directories
- [x] Test suite (42 tests, all passing)
- [x] README.md with setup instructions
- [x] docs/SECURITY.md
- [x] docs/ROADMAP.md
- [x] docs/AI_USAGE.md
- [x] Frontend interface (bonus)

## Directory Structure

```
invisible_banking_service/
├── app/
│   ├── main.py           # FastAPI app entry point (serves frontend too)
│   ├── config.py         # Settings from environment
│   ├── database.py       # Async SQLite setup
│   ├── models/           # SQLAlchemy models (user, account, transaction, card, statement)
│   ├── schemas/          # Pydantic schemas for validation
│   ├── routers/          # API endpoint handlers
│   ├── services/         # Business logic layer
│   └── utils/            # Security helpers (JWT, password hashing)
├── frontend/
│   ├── index.html        # Single-page app
│   ├── css/styles.css    # Styling
│   └── js/
│       ├── api.js        # API client
│       └── app.js        # UI logic
├── tests/                # pytest test suite
├── docs/                 # Documentation
├── requirements.txt      # Python dependencies
├── .env.example          # Environment template
└── .env                  # Active environment (copy of .env.example)
```

## Quick Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Run tests
pytest -v

# Start server
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# Access points
# Frontend: http://localhost:8000/
# API Docs: http://localhost:8000/api/docs
```

## Recent Session Notes (2026-01-11)

1. **Fixed Python 3.13 compatibility**: Updated pydantic versions in requirements.txt (was failing to build pydantic-core)

2. **Created frontend**: Built a complete single-page web app with:
   - Login/Signup forms
   - Dashboard with navigation
   - Account management (create, freeze, unfreeze, close)
   - Transaction history with deposit/withdraw modals
   - Money transfer form
   - Card management (request, activate, block, change PIN)
   - Statement generation and viewing

3. **Modified `app/main.py`**: Added static file serving for frontend

4. **All 42 tests pass**

## Known Issues / Future Work

- See `docs/ROADMAP.md` for future enhancements
- Frontend could be improved with a proper framework (React/Vue)
- Add rate limiting for production
- Add email verification flow
- Add 2FA support

## Test User (if database exists)

```
Email: demo@example.com
Password: DemoPass123!
```

## Environment Variables

Copy `.env.example` to `.env`. Key settings:
- `SECRET_KEY`: JWT signing key (change in production!)
- `DATABASE_URL`: SQLite path
- `ACCESS_TOKEN_EXPIRE_MINUTES`: Token lifetime (default 30)

---
*Last updated: 2026-01-11 by Claude Code (Opus 4.5)*
