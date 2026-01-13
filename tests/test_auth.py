"""Tests for authentication endpoints."""
import pytest
from httpx import AsyncClient


class TestSignup:
    """Tests for user registration."""

    @pytest.mark.asyncio
    async def test_signup_success(self, client: AsyncClient):
        """Test successful user registration."""
        user_data = {
            "email": "newuser@example.com",
            "password": "SecurePass123!",
            "first_name": "John",
            "last_name": "Doe"
        }

        response = await client.post("/api/v1/auth/signup", json=user_data)

        assert response.status_code == 201
        data = response.json()
        assert data["email"] == user_data["email"]
        assert data["first_name"] == user_data["first_name"]
        assert data["last_name"] == user_data["last_name"]
        assert "hashed_password" not in data
        assert data["is_active"] is True

    @pytest.mark.asyncio
    async def test_signup_duplicate_email(self, client: AsyncClient, test_user: dict):
        """Test registration with existing email."""
        user_data = {
            "email": test_user["email"],
            "password": "AnotherPass123!",
            "first_name": "Another",
            "last_name": "User"
        }

        response = await client.post("/api/v1/auth/signup", json=user_data)

        assert response.status_code == 400
        assert "already registered" in response.json()["detail"].lower()

    @pytest.mark.asyncio
    async def test_signup_weak_password(self, client: AsyncClient):
        """Test registration with weak password."""
        user_data = {
            "email": "weak@example.com",
            "password": "weak",
            "first_name": "Weak",
            "last_name": "Password"
        }

        response = await client.post("/api/v1/auth/signup", json=user_data)

        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_signup_invalid_email(self, client: AsyncClient):
        """Test registration with invalid email."""
        user_data = {
            "email": "not-an-email",
            "password": "SecurePass123!",
            "first_name": "Invalid",
            "last_name": "Email"
        }

        response = await client.post("/api/v1/auth/signup", json=user_data)

        assert response.status_code == 422


class TestLogin:
    """Tests for user login."""

    @pytest.mark.asyncio
    async def test_login_success(self, client: AsyncClient, test_user: dict):
        """Test successful login."""
        login_data = {
            "username": test_user["email"],
            "password": test_user["password"]
        }

        response = await client.post("/api/v1/auth/login", data=login_data)

        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"

    @pytest.mark.asyncio
    async def test_login_wrong_password(self, client: AsyncClient, test_user: dict):
        """Test login with wrong password."""
        login_data = {
            "username": test_user["email"],
            "password": "WrongPassword123!"
        }

        response = await client.post("/api/v1/auth/login", data=login_data)

        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_login_nonexistent_user(self, client: AsyncClient):
        """Test login with non-existent user."""
        login_data = {
            "username": "nonexistent@example.com",
            "password": "SomePass123!"
        }

        response = await client.post("/api/v1/auth/login", data=login_data)

        assert response.status_code == 401


class TestTokenRefresh:
    """Tests for token refresh."""

    @pytest.mark.asyncio
    async def test_refresh_token_success(self, client: AsyncClient, test_user: dict):
        """Test successful token refresh."""
        refresh_data = {"refresh_token": test_user["refresh_token"]}

        response = await client.post("/api/v1/auth/refresh", json=refresh_data)

        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data

    @pytest.mark.asyncio
    async def test_refresh_token_invalid(self, client: AsyncClient):
        """Test refresh with invalid token."""
        refresh_data = {"refresh_token": "invalid-token"}

        response = await client.post("/api/v1/auth/refresh", json=refresh_data)

        assert response.status_code == 401
