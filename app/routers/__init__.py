"""API routers package."""
from app.routers.auth import router as auth_router
from app.routers.users import router as users_router
from app.routers.accounts import router as accounts_router
from app.routers.transactions import router as transactions_router
from app.routers.transfers import router as transfers_router
from app.routers.cards import router as cards_router
from app.routers.statements import router as statements_router
from app.routers.external_accounts import router as external_accounts_router

__all__ = [
    "auth_router",
    "users_router",
    "accounts_router",
    "transactions_router",
    "transfers_router",
    "cards_router",
    "statements_router",
    "external_accounts_router"
]
