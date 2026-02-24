"""
Tests for user endpoints.
"""
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_get_me(client: AsyncClient, test_user):
    """Test getting current user profile."""
    # Login first
    login_response = await client.post(
        "/api/v1/auth/login",
        data={
            "username": "1234567890",
            "password": "testpassword123",
        },
    )
    token = login_response.json()["access_token"]
    
    response = await client.get(
        "/api/v1/users/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["phone"] == "1234567890"


@pytest.mark.asyncio
async def test_update_me(client: AsyncClient, test_user):
    """Test updating current user profile."""
    # Login first
    login_response = await client.post(
        "/api/v1/auth/login",
        data={
            "username": "1234567890",
            "password": "testpassword123",
        },
    )
    token = login_response.json()["access_token"]
    
    response = await client.patch(
        "/api/v1/users/me",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "full_name": "Updated Name",
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["full_name"] == "Updated Name"


@pytest.mark.asyncio
async def test_list_users_as_admin(client: AsyncClient, test_admin):
    """Test listing users as admin."""
    # Login as admin
    login_response = await client.post(
        "/api/v1/auth/login",
        data={
            "username": "0987654321",
            "password": "adminpassword123",
        },
    )
    token = login_response.json()["access_token"]
    
    response = await client.get(
        "/api/v1/users/",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


@pytest.mark.asyncio
async def test_list_users_as_non_admin(client: AsyncClient, test_user):
    """Test listing users as non-admin (should fail)."""
    # Login as regular user
    login_response = await client.post(
        "/api/v1/auth/login",
        data={
            "username": "1234567890",
            "password": "testpassword123",
        },
    )
    token = login_response.json()["access_token"]
    
    response = await client.get(
        "/api/v1/users/",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 403
