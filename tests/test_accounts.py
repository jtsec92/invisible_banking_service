"""Tests for account endpoints."""
import pytest
from httpx import AsyncClient


class TestCreateAccount:
    """Tests for account creation."""

    @pytest.mark.asyncio
    async def test_create_checking_account(self, client: AsyncClient, auth_headers: dict):
        """Test creating a checking account."""
        account_data = {
            "account_type": "checking",
            "currency": "USD",
            "initial_deposit": "500.00"
        }

        response = await client.post(
            "/api/v1/accounts",
            json=account_data,
            headers=auth_headers
        )

        assert response.status_code == 201
        data = response.json()
        assert data["account_type"] == "checking"
        assert data["currency"] == "USD"
        assert float(data["balance"]) == 500.00
        assert data["status"] == "active"
        assert len(data["account_number"]) == 10

    @pytest.mark.asyncio
    async def test_create_savings_account(self, client: AsyncClient, auth_headers: dict):
        """Test creating a savings account."""
        account_data = {
            "account_type": "savings",
            "currency": "USD",
            "initial_deposit": "1000.00"
        }

        response = await client.post(
            "/api/v1/accounts",
            json=account_data,
            headers=auth_headers
        )

        assert response.status_code == 201
        data = response.json()
        assert data["account_type"] == "savings"

    @pytest.mark.asyncio
    async def test_create_account_unauthorized(self, client: AsyncClient):
        """Test creating account without authentication."""
        account_data = {"account_type": "checking"}

        response = await client.post("/api/v1/accounts", json=account_data)

        assert response.status_code == 401


class TestListAccounts:
    """Tests for listing accounts."""

    @pytest.mark.asyncio
    async def test_list_accounts(self, client: AsyncClient, auth_headers: dict, test_account: dict):
        """Test listing user accounts."""
        response = await client.get("/api/v1/accounts", headers=auth_headers)

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1
        assert any(acc["id"] == test_account["id"] for acc in data)


class TestGetAccount:
    """Tests for getting account details."""

    @pytest.mark.asyncio
    async def test_get_account_success(self, client: AsyncClient, auth_headers: dict, test_account: dict):
        """Test getting account by ID."""
        response = await client.get(
            f"/api/v1/accounts/{test_account['id']}",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == test_account["id"]
        assert data["account_number"] == test_account["account_number"]

    @pytest.mark.asyncio
    async def test_get_account_not_found(self, client: AsyncClient, auth_headers: dict):
        """Test getting non-existent account."""
        response = await client.get("/api/v1/accounts/99999", headers=auth_headers)

        assert response.status_code == 404


class TestAccountBalance:
    """Tests for balance inquiry."""

    @pytest.mark.asyncio
    async def test_get_balance(self, client: AsyncClient, auth_headers: dict, test_account: dict):
        """Test getting account balance."""
        response = await client.get(
            f"/api/v1/accounts/{test_account['id']}/balance",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert data["account_number"] == test_account["account_number"]
        assert "balance" in data
        assert "available_balance" in data
        assert "as_of" in data


class TestAccountOperations:
    """Tests for account operations (freeze, unfreeze, close)."""

    @pytest.mark.asyncio
    async def test_freeze_account(self, client: AsyncClient, auth_headers: dict, test_account: dict):
        """Test freezing an account."""
        response = await client.post(
            f"/api/v1/accounts/{test_account['id']}/freeze",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "frozen"

    @pytest.mark.asyncio
    async def test_unfreeze_account(self, client: AsyncClient, auth_headers: dict, test_account: dict):
        """Test unfreezing an account."""
        # First freeze
        await client.post(
            f"/api/v1/accounts/{test_account['id']}/freeze",
            headers=auth_headers
        )

        # Then unfreeze
        response = await client.post(
            f"/api/v1/accounts/{test_account['id']}/unfreeze",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "active"

    @pytest.mark.asyncio
    async def test_close_account_with_balance(self, client: AsyncClient, auth_headers: dict, test_account: dict):
        """Test closing account with non-zero balance."""
        response = await client.post(
            f"/api/v1/accounts/{test_account['id']}/close",
            headers=auth_headers
        )

        assert response.status_code == 400
        assert "zero balance" in response.json()["detail"].lower()
