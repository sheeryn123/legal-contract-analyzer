import io
import os
import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.contract import Contract
from app.models.user import User
from app.models.team import Team
from tests.conftest import SAMPLE_CONTRACT_TEXT


@pytest.mark.asyncio
class TestContractEndpoints:

    async def test_upload_text_contract(
        self, client: AsyncClient, test_user: User, test_team: Team, auth_headers: dict
    ):
        file_content = SAMPLE_CONTRACT_TEXT.encode("utf-8")
        response = await client.post(
            "/api/contracts/",
            files={"file": ("test_agreement.txt", file_content, "text/plain")},
            data={"title": "Test Agreement"},
            headers=auth_headers,
        )
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "Test Agreement"
        assert data["filename"] == "test_agreement.txt"
        assert data["status"] == "uploaded"
        assert data["file_type"] == "text/plain"

    async def test_upload_invalid_file_type(
        self, client: AsyncClient, auth_headers: dict
    ):
        file_content = b"<html><body>Hello</body></html>"
        response = await client.post(
            "/api/contracts/",
            files={"file": ("test.html", file_content, "text/html")},
            headers=auth_headers,
        )
        assert response.status_code == 400

    async def test_list_contracts(
        self, client: AsyncClient, test_contract: Contract, auth_headers: dict
    ):
        response = await client.get("/api/contracts/", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert "total" in data
        assert data["total"] >= 1

    async def test_list_contracts_with_search(
        self, client: AsyncClient, test_contract: Contract, auth_headers: dict
    ):
        response = await client.get(
            "/api/contracts/?search=Service", headers=auth_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert data["total"] >= 1

    async def test_list_contracts_with_status_filter(
        self, client: AsyncClient, test_contract: Contract, auth_headers: dict
    ):
        response = await client.get(
            "/api/contracts/?status=uploaded", headers=auth_headers
        )
        assert response.status_code == 200

    async def test_get_contract_detail(
        self, client: AsyncClient, test_contract: Contract, auth_headers: dict
    ):
        response = await client.get(
            f"/api/contracts/{test_contract.id}", headers=auth_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == test_contract.id
        assert data["title"] == "Test Service Agreement"

    async def test_get_contract_not_found(
        self, client: AsyncClient, auth_headers: dict
    ):
        response = await client.get("/api/contracts/99999", headers=auth_headers)
        assert response.status_code == 404

    async def test_update_contract(
        self, client: AsyncClient, test_contract: Contract, auth_headers: dict
    ):
        response = await client.put(
            f"/api/contracts/{test_contract.id}",
            json={"title": "Updated Title"},
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Updated Title"

    async def test_delete_contract(
        self, client: AsyncClient, test_contract: Contract, auth_headers: dict
    ):
        response = await client.delete(
            f"/api/contracts/{test_contract.id}", headers=auth_headers
        )
        assert response.status_code == 204

    async def test_get_dashboard(
        self, client: AsyncClient, test_contract: Contract, auth_headers: dict
    ):
        response = await client.get("/api/contracts/dashboard", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert "total_contracts" in data
        assert "average_risk_score" in data
        assert "risk_distribution" in data

    async def test_get_contract_versions(
        self, client: AsyncClient, test_contract: Contract, auth_headers: dict
    ):
        response = await client.get(
            f"/api/contracts/{test_contract.id}/versions", headers=auth_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    async def test_unauthorized_access(self, client: AsyncClient, test_contract: Contract):
        response = await client.get(f"/api/contracts/{test_contract.id}")
        assert response.status_code == 403
