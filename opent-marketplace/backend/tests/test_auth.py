"""
Tests for authentication endpoints.
"""
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_register_user(client: AsyncClient):
    """Test user registration."""
    response = await client.post(
        "/api/v1/auth/register",
        json={
            "phone": "9876543210",
            "full_name": "New User",
            "password": "newpassword123",
            "email": "newuser@example.com",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["phone"] == "9876543210"
    assert data["full_name"] == "New User"
    assert data["email"] == "newuser@example.com"
    assert "id" in data


@pytest.mark.asyncio
async def test_register_duplicate_phone(client: AsyncClient, test_user):
    """Test registration with duplicate phone number."""
    response = await client.post(
        "/api/v1/auth/register",
        json={
            "phone": "1234567890",  # Same as test_user
            "full_name": "Another User",
            "password": "password123",
        },
    )
    assert response.status_code == 400
    assert "already registered" in response.json()["detail"]


@pytest.mark.asyncio
async def test_login_success(client: AsyncClient, test_user):
    """Test successful login."""
    response = await client.post(
        "/api/v1/auth/login",
        data={
            "username": "1234567890",
            "password": "testpassword123",
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_login_invalid_credentials(client: AsyncClient):
    """Test login with invalid credentials."""
    response = await client.post(
        "/api/v1/auth/login",
        data={
            "username": "9999999999",
            "password": "wrongpassword",
        },
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_me_authenticated(client: AsyncClient, test_user):
    """Test getting current user info when authenticated."""
    # First login
    login_response = await client.post(
        "/api/v1/auth/login",
        data={
            "username": "1234567890",
            "password": "testpassword123",
        },
    )
    token = login_response.json()["access_token"]
    
    # Then get me
    response = await client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["phone"] == "1234567890"
    assert data["full_name"] == "Test User"


@pytest.mark.asyncio
async def test_get_me_unauthenticated(client: AsyncClient):
    """Test getting current user info without authentication."""
    response = await client.get("/api/v1/auth/me")
    assert response.status_code == 403
