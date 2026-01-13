"""Tests for card endpoints."""
import pytest
from httpx import AsyncClient


class TestCreateCard:
    """Tests for card creation."""

    @pytest.mark.asyncio
    async def test_create_debit_card(self, client: AsyncClient, auth_headers: dict, test_account: dict):
        """Test creating a debit card."""
        card_data = {
            "card_type": "debit",
            "account_id": test_account["id"],
            "pin": "1234"
        }

        response = await client.post(
            "/api/v1/cards",
            json=card_data,
            headers=auth_headers
        )

        assert response.status_code == 201
        data = response.json()
        assert data["card_type"] == "debit"
        assert len(data["card_number_last_four"]) == 4
        assert data["status"] == "inactive"  # New cards are inactive
        assert data["account_id"] == test_account["id"]

    @pytest.mark.asyncio
    async def test_create_card_invalid_pin(self, client: AsyncClient, auth_headers: dict, test_account: dict):
        """Test creating card with invalid PIN."""
        card_data = {
            "card_type": "debit",
            "account_id": test_account["id"],
            "pin": "abc"  # Non-numeric PIN
        }

        response = await client.post(
            "/api/v1/cards",
            json=card_data,
            headers=auth_headers
        )

        assert response.status_code == 422


class TestListCards:
    """Tests for listing cards."""

    @pytest.mark.asyncio
    async def test_list_user_cards(self, client: AsyncClient, auth_headers: dict, test_account: dict):
        """Test listing all user cards."""
        # Create a card first
        await client.post(
            "/api/v1/cards",
            json={"card_type": "debit", "account_id": test_account["id"], "pin": "1234"},
            headers=auth_headers
        )

        response = await client.get("/api/v1/cards", headers=auth_headers)

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1


class TestCardOperations:
    """Tests for card operations."""

    @pytest.mark.asyncio
    async def test_activate_card(self, client: AsyncClient, auth_headers: dict, test_account: dict):
        """Test activating a card."""
        # Create card
        card_response = await client.post(
            "/api/v1/cards",
            json={"card_type": "debit", "account_id": test_account["id"], "pin": "1234"},
            headers=auth_headers
        )
        card_id = card_response.json()["id"]

        # Activate card
        response = await client.post(
            f"/api/v1/cards/{card_id}/activate",
            json={"pin": "1234"},
            headers=auth_headers
        )

        assert response.status_code == 200
        assert response.json()["status"] == "active"

    @pytest.mark.asyncio
    async def test_activate_card_wrong_pin(self, client: AsyncClient, auth_headers: dict, test_account: dict):
        """Test activating card with wrong PIN."""
        # Create card
        card_response = await client.post(
            "/api/v1/cards",
            json={"card_type": "debit", "account_id": test_account["id"], "pin": "1234"},
            headers=auth_headers
        )
        card_id = card_response.json()["id"]

        # Try to activate with wrong PIN
        response = await client.post(
            f"/api/v1/cards/{card_id}/activate",
            json={"pin": "9999"},
            headers=auth_headers
        )

        assert response.status_code == 400

    @pytest.mark.asyncio
    async def test_block_card(self, client: AsyncClient, auth_headers: dict, test_account: dict):
        """Test blocking a card."""
        # Create and activate card
        card_response = await client.post(
            "/api/v1/cards",
            json={"card_type": "debit", "account_id": test_account["id"], "pin": "1234"},
            headers=auth_headers
        )
        card_id = card_response.json()["id"]

        await client.post(
            f"/api/v1/cards/{card_id}/activate",
            json={"pin": "1234"},
            headers=auth_headers
        )

        # Block card
        response = await client.post(
            f"/api/v1/cards/{card_id}/block",
            headers=auth_headers
        )

        assert response.status_code == 200
        assert response.json()["status"] == "blocked"

    @pytest.mark.asyncio
    async def test_change_pin(self, client: AsyncClient, auth_headers: dict, test_account: dict):
        """Test changing card PIN."""
        # Create card
        card_response = await client.post(
            "/api/v1/cards",
            json={"card_type": "debit", "account_id": test_account["id"], "pin": "1234"},
            headers=auth_headers
        )
        card_id = card_response.json()["id"]

        # Change PIN
        response = await client.post(
            f"/api/v1/cards/{card_id}/change-pin",
            json={"current_pin": "1234", "new_pin": "5678"},
            headers=auth_headers
        )

        assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_update_card_settings(self, client: AsyncClient, auth_headers: dict, test_account: dict):
        """Test updating card settings."""
        # Create card
        card_response = await client.post(
            "/api/v1/cards",
            json={"card_type": "debit", "account_id": test_account["id"], "pin": "1234"},
            headers=auth_headers
        )
        card_id = card_response.json()["id"]

        # Update settings
        response = await client.put(
            f"/api/v1/cards/{card_id}",
            json={"daily_limit": 10000, "is_contactless": False},
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert data["daily_limit"] == 10000
        assert data["is_contactless"] is False
