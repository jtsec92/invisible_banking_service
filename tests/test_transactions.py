"""Tests for transaction endpoints."""
import pytest
from httpx import AsyncClient


class TestDeposit:
    """Tests for deposit transactions."""

    @pytest.mark.asyncio
    async def test_deposit_success(self, client: AsyncClient, auth_headers: dict, test_account: dict):
        """Test successful deposit."""
        response = await client.post(
            f"/api/v1/transactions/deposit/{test_account['id']}",
            json={"amount": "250.00", "description": "Test deposit"},
            headers=auth_headers
        )

        assert response.status_code == 201
        data = response.json()
        assert data["transaction_type"] == "deposit"
        assert float(data["amount"]) == 250.00
        assert float(data["balance_after"]) == 1250.00  # 1000 + 250
        assert data["status"] == "completed"
        assert "reference_number" in data

    @pytest.mark.asyncio
    async def test_deposit_invalid_amount(self, client: AsyncClient, auth_headers: dict, test_account: dict):
        """Test deposit with invalid amount."""
        response = await client.post(
            f"/api/v1/transactions/deposit/{test_account['id']}",
            json={"amount": "-100.00"},
            headers=auth_headers
        )

        assert response.status_code == 422


class TestWithdrawal:
    """Tests for withdrawal transactions."""

    @pytest.mark.asyncio
    async def test_withdrawal_success(self, client: AsyncClient, auth_headers: dict, test_account: dict):
        """Test successful withdrawal."""
        response = await client.post(
            f"/api/v1/transactions/withdraw/{test_account['id']}",
            json={"amount": "200.00", "description": "Test withdrawal"},
            headers=auth_headers
        )

        assert response.status_code == 201
        data = response.json()
        assert data["transaction_type"] == "withdrawal"
        assert float(data["amount"]) == 200.00
        assert float(data["balance_after"]) == 800.00  # 1000 - 200
        assert data["status"] == "completed"

    @pytest.mark.asyncio
    async def test_withdrawal_insufficient_funds(self, client: AsyncClient, auth_headers: dict, test_account: dict):
        """Test withdrawal with insufficient funds."""
        response = await client.post(
            f"/api/v1/transactions/withdraw/{test_account['id']}",
            json={"amount": "50000.00"},
            headers=auth_headers
        )

        assert response.status_code == 400
        assert "insufficient" in response.json()["detail"].lower()


class TestTransactionHistory:
    """Tests for transaction history."""

    @pytest.mark.asyncio
    async def test_list_transactions(self, client: AsyncClient, auth_headers: dict, test_account: dict):
        """Test listing account transactions."""
        # Make some transactions first
        await client.post(
            f"/api/v1/transactions/deposit/{test_account['id']}",
            json={"amount": "100.00"},
            headers=auth_headers
        )
        await client.post(
            f"/api/v1/transactions/withdraw/{test_account['id']}",
            json={"amount": "50.00"},
            headers=auth_headers
        )

        response = await client.get(
            f"/api/v1/transactions/account/{test_account['id']}",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert "transactions" in data
        assert "total" in data
        assert "page" in data
        assert data["total"] >= 2

    @pytest.mark.asyncio
    async def test_list_transactions_pagination(self, client: AsyncClient, auth_headers: dict, test_account: dict):
        """Test transaction pagination."""
        response = await client.get(
            f"/api/v1/transactions/account/{test_account['id']}",
            params={"page": 1, "page_size": 5},
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert data["page"] == 1
        assert data["page_size"] == 5


class TestTransfer:
    """Tests for money transfers."""

    @pytest.mark.asyncio
    async def test_transfer_success(self, client: AsyncClient, auth_headers: dict, test_account: dict):
        """Test successful transfer between accounts."""
        # Create a second account
        second_account = await client.post(
            "/api/v1/accounts",
            json={"account_type": "savings", "initial_deposit": "0"},
            headers=auth_headers
        )
        second_account_data = second_account.json()

        # Transfer money
        transfer_data = {
            "from_account_id": test_account["id"],
            "to_account_number": second_account_data["account_number"],
            "amount": "300.00",
            "description": "Test transfer"
        }

        response = await client.post(
            "/api/v1/transfers",
            json=transfer_data,
            headers=auth_headers
        )

        assert response.status_code == 201
        data = response.json()
        assert data["transaction_type"] == "transfer_out"
        assert float(data["amount"]) == 300.00
        assert float(data["balance_after"]) == 700.00  # 1000 - 300

    @pytest.mark.asyncio
    async def test_transfer_insufficient_funds(self, client: AsyncClient, auth_headers: dict, test_account: dict):
        """Test transfer with insufficient funds."""
        # Create a second account
        second_account = await client.post(
            "/api/v1/accounts",
            json={"account_type": "savings", "initial_deposit": "0"},
            headers=auth_headers
        )
        second_account_data = second_account.json()

        transfer_data = {
            "from_account_id": test_account["id"],
            "to_account_number": second_account_data["account_number"],
            "amount": "50000.00"
        }

        response = await client.post(
            "/api/v1/transfers",
            json=transfer_data,
            headers=auth_headers
        )

        assert response.status_code == 400
        assert "insufficient" in response.json()["detail"].lower()

    @pytest.mark.asyncio
    async def test_transfer_to_same_account(self, client: AsyncClient, auth_headers: dict, test_account: dict):
        """Test transfer to same account."""
        transfer_data = {
            "from_account_id": test_account["id"],
            "to_account_number": test_account["account_number"],
            "amount": "100.00"
        }

        response = await client.post(
            "/api/v1/transfers",
            json=transfer_data,
            headers=auth_headers
        )

        assert response.status_code == 400
        assert "same account" in response.json()["detail"].lower()
