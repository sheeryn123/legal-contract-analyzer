import pytest
import pytest_asyncio
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import create_access_token, verify_password, hash_password
from app.models.user import User


@pytest.mark.asyncio
class TestAuthEndpoints:

    async def test_register_user(self, client: AsyncClient):
        response = await client.post("/api/auth/register", json={
            "email": "newuser@example.com",
            "password": "strongpassword123",
            "full_name": "New User",
        })
        assert response.status_code == 201
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["user"]["email"] == "newuser@example.com"
        assert data["user"]["full_name"] == "New User"

    async def test_register_with_team(self, client: AsyncClient):
        response = await client.post("/api/auth/register", json={
            "email": "teamowner@example.com",
            "password": "strongpassword123",
            "full_name": "Team Owner",
            "team_name": "My Legal Team",
        })
        assert response.status_code == 201
        data = response.json()
        assert data["user"]["role"] == "owner"
        assert data["user"]["team_id"] is not None

    async def test_register_duplicate_email(self, client: AsyncClient, test_user: User):
        response = await client.post("/api/auth/register", json={
            "email": "test@example.com",
            "password": "password123456",
            "full_name": "Duplicate User",
        })
        assert response.status_code == 409

    async def test_register_weak_password(self, client: AsyncClient):
        response = await client.post("/api/auth/register", json={
            "email": "weak@example.com",
            "password": "short",
            "full_name": "Weak Pass User",
        })
        assert response.status_code == 422

    async def test_login_success(self, client: AsyncClient, test_user: User):
        response = await client.post("/api/auth/login", json={
            "email": "test@example.com",
            "password": "testpassword123",
        })
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["user"]["email"] == "test@example.com"

    async def test_login_wrong_password(self, client: AsyncClient, test_user: User):
        response = await client.post("/api/auth/login", json={
            "email": "test@example.com",
            "password": "wrongpassword",
        })
        assert response.status_code == 401

    async def test_login_nonexistent_email(self, client: AsyncClient):
        response = await client.post("/api/auth/login", json={
            "email": "nobody@example.com",
            "password": "password123",
        })
        assert response.status_code == 401

    async def test_get_me(self, client: AsyncClient, test_user: User, auth_headers: dict):
        response = await client.get("/api/auth/me", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == "test@example.com"
        assert data["full_name"] == "Test User"

    async def test_get_me_unauthorized(self, client: AsyncClient):
        response = await client.get("/api/auth/me")
        assert response.status_code == 403

    async def test_get_me_invalid_token(self, client: AsyncClient):
        response = await client.get(
            "/api/auth/me",
            headers={"Authorization": "Bearer invalidtoken123"},
        )
        assert response.status_code == 401

    async def test_update_profile(self, client: AsyncClient, test_user: User, auth_headers: dict):
        response = await client.put("/api/auth/me", json={
            "full_name": "Updated Name",
        }, headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["full_name"] == "Updated Name"

    async def test_change_password(self, client: AsyncClient, test_user: User, auth_headers: dict):
        response = await client.post("/api/auth/change-password", json={
            "current_password": "testpassword123",
            "new_password": "newstrongpassword456",
        }, headers=auth_headers)
        assert response.status_code == 200

    async def test_change_password_wrong_current(self, client: AsyncClient, test_user: User, auth_headers: dict):
        response = await client.post("/api/auth/change-password", json={
            "current_password": "wrongcurrent",
            "new_password": "newpassword123",
        }, headers=auth_headers)
        assert response.status_code == 400


@pytest.mark.asyncio
class TestSecurityUtils:

    async def test_hash_and_verify_password(self):
        hashed = hash_password("mysecretpassword")
        assert hashed != "mysecretpassword"
        assert verify_password("mysecretpassword", hashed) is True
        assert verify_password("wrongpassword", hashed) is False

    async def test_create_access_token(self):
        token = create_access_token({"sub": "123", "email": "test@test.com"})
        assert isinstance(token, str)
        assert len(token) > 20

    async def test_access_token_decode(self):
        from app.core.security import decode_access_token
        token = create_access_token({"sub": "42", "email": "test@test.com"})
        payload = decode_access_token(token)
        assert payload is not None
        assert payload["sub"] == "42"
        assert payload["type"] == "access"

    async def test_refresh_token_create_and_decode(self):
        from app.core.security import create_refresh_token, decode_refresh_token
        token = create_refresh_token({"sub": "42", "email": "test@test.com"})
        payload = decode_refresh_token(token)
        assert payload is not None
        assert payload["sub"] == "42"
        assert payload["type"] == "refresh"

    async def test_decode_invalid_token(self):
        from app.core.security import decode_access_token
        result = decode_access_token("totally.invalid.token")
        assert result is None
