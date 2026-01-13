"""Main FastAPI application."""
import os
from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles

from app.config import get_settings
from app.database import init_db, close_db
from app.routers import (
    auth_router,
    users_router,
    accounts_router,
    transactions_router,
    transfers_router,
    cards_router,
    statements_router,
    external_accounts_router
)

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # Startup
    await init_db()
    yield
    # Shutdown
    await close_db()


app = FastAPI(
    title=settings.APP_NAME,
    description="""
    A secure REST API for banking operations.

    ## Features
    - User registration and authentication
    - Account management (checking, savings, money market)
    - Transaction processing (deposits, withdrawals)
    - Money transfers between accounts
    - Card management (debit/credit cards)
    - Statement generation

    ## Security
    - JWT-based authentication
    - Password hashing with bcrypt
    - Input validation
    - SQL injection prevention via ORM
    """,
    version=settings.APP_VERSION,
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Handle unexpected exceptions."""
    return JSONResponse(
        status_code=500,
        content={"detail": "An unexpected error occurred. Please try again later."}
    )


# Health check endpoint
@app.get("/health", tags=["Health"])
async def health_check():
    """Check service health."""
    return {"status": "healthy", "version": settings.APP_VERSION}


# Include routers with /api/v1 prefix
API_PREFIX = "/api/v1"

app.include_router(auth_router, prefix=API_PREFIX)
app.include_router(users_router, prefix=API_PREFIX)
app.include_router(accounts_router, prefix=API_PREFIX)
app.include_router(transactions_router, prefix=API_PREFIX)
app.include_router(transfers_router, prefix=API_PREFIX)
app.include_router(cards_router, prefix=API_PREFIX)
app.include_router(statements_router, prefix=API_PREFIX)
app.include_router(external_accounts_router, prefix=API_PREFIX)

# Serve frontend static files
FRONTEND_DIR = Path(__file__).parent.parent / "frontend"
if FRONTEND_DIR.exists():
    app.mount("/css", StaticFiles(directory=FRONTEND_DIR / "css"), name="css")
    app.mount("/js", StaticFiles(directory=FRONTEND_DIR / "js"), name="js")

    @app.get("/", include_in_schema=False)
    async def serve_frontend():
        """Serve the frontend application."""
        return FileResponse(FRONTEND_DIR / "index.html")

    @app.get("/reset-password", include_in_schema=False)
    async def serve_reset_password():
        """Serve the frontend for password reset (SPA route)."""
        return FileResponse(FRONTEND_DIR / "index.html")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
