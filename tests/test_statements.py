"""Tests for statement endpoints."""
import pytest
from httpx import AsyncClient
from datetime import date, timedelta


class TestGenerateStatement:
    """Tests for statement generation."""

    @pytest.mark.asyncio
    async def test_generate_monthly_statement(self, client: AsyncClient, auth_headers: dict, test_account: dict):
        """Test generating a monthly statement."""
        # Make some transactions first
        await client.post(
            f"/api/v1/transactions/deposit/{test_account['id']}",
            params={"amount": "500.00"},
            headers=auth_headers
        )
        await client.post(
            f"/api/v1/transactions/withdraw/{test_account['id']}",
            params={"amount": "100.00"},
            headers=auth_headers
        )

        statement_data = {
            "account_id": test_account["id"],
            "period_type": "monthly"
        }

        response = await client.post(
            "/api/v1/statements",
            json=statement_data,
            headers=auth_headers
        )

        assert response.status_code == 201
        data = response.json()
        assert data["period_type"] == "monthly"
        assert "statement_number" in data
        assert "opening_balance" in data
        assert "closing_balance" in data
        assert "total_credits" in data
        assert "total_debits" in data

    @pytest.mark.asyncio
    async def test_generate_custom_statement(self, client: AsyncClient, auth_headers: dict, test_account: dict):
        """Test generating a custom period statement."""
        today = date.today()
        start = today - timedelta(days=30)

        statement_data = {
            "account_id": test_account["id"],
            "period_type": "custom",
            "start_date": start.isoformat(),
            "end_date": today.isoformat()
        }

        response = await client.post(
            "/api/v1/statements",
            json=statement_data,
            headers=auth_headers
        )

        assert response.status_code == 201
        data = response.json()
        assert data["period_type"] == "custom"
        assert data["start_date"] == start.isoformat()
        assert data["end_date"] == today.isoformat()

    @pytest.mark.asyncio
    async def test_generate_statement_missing_dates(self, client: AsyncClient, auth_headers: dict, test_account: dict):
        """Test generating custom statement without required dates."""
        statement_data = {
            "account_id": test_account["id"],
            "period_type": "custom"
            # Missing start_date and end_date
        }

        response = await client.post(
            "/api/v1/statements",
            json=statement_data,
            headers=auth_headers
        )

        assert response.status_code == 422


class TestGetStatement:
    """Tests for retrieving statements."""

    @pytest.mark.asyncio
    async def test_get_statement_by_id(self, client: AsyncClient, auth_headers: dict, test_account: dict):
        """Test getting statement by ID."""
        # Generate a statement first
        statement_response = await client.post(
            "/api/v1/statements",
            json={"account_id": test_account["id"], "period_type": "monthly"},
            headers=auth_headers
        )
        statement_id = statement_response.json()["id"]

        response = await client.get(
            f"/api/v1/statements/{statement_id}",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == statement_id

    @pytest.mark.asyncio
    async def test_get_statement_detail(self, client: AsyncClient, auth_headers: dict, test_account: dict):
        """Test getting detailed statement with transactions."""
        # Make transactions
        await client.post(
            f"/api/v1/transactions/deposit/{test_account['id']}",
            params={"amount": "200.00"},
            headers=auth_headers
        )

        # Generate statement
        today = date.today()
        start = today - timedelta(days=1)
        statement_response = await client.post(
            "/api/v1/statements",
            json={
                "account_id": test_account["id"],
                "period_type": "custom",
                "start_date": start.isoformat(),
                "end_date": today.isoformat()
            },
            headers=auth_headers
        )
        statement_id = statement_response.json()["id"]

        response = await client.get(
            f"/api/v1/statements/{statement_id}/detail",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert "transactions" in data
        assert "account_number" in data
        assert "account_holder_name" in data


class TestListStatements:
    """Tests for listing statements."""

    @pytest.mark.asyncio
    async def test_list_account_statements(self, client: AsyncClient, auth_headers: dict, test_account: dict):
        """Test listing statements for an account."""
        # Generate a few statements
        for period in ["monthly", "quarterly"]:
            await client.post(
                "/api/v1/statements",
                json={"account_id": test_account["id"], "period_type": period},
                headers=auth_headers
            )

        response = await client.get(
            f"/api/v1/statements/account/{test_account['id']}",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 2
