import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.contract import Contract
from app.models.clause import Clause
from app.models.user import User
from app.models.team import Team
from app.models.risk_rule import RiskRule
from app.core.security import create_access_token, hash_password


@pytest.mark.asyncio
class TestHealthCheck:

    async def test_health_endpoint(self, client: AsyncClient):
        response = await client.get("/api/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "version" in data


@pytest.mark.asyncio
class TestClausesAPI:

    async def test_get_contract_clauses(
        self, client: AsyncClient, analyzed_contract: Contract, auth_headers: dict
    ):
        response = await client.get(
            f"/api/clauses/contract/{analyzed_contract.id}",
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1

    async def test_get_clauses_by_type(
        self, client: AsyncClient, analyzed_contract: Contract, auth_headers: dict
    ):
        response = await client.get(
            f"/api/clauses/contract/{analyzed_contract.id}?clause_type=termination",
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        for clause in data:
            assert clause["clause_type"] == "termination"

    async def test_get_clauses_by_risk_level(
        self, client: AsyncClient, analyzed_contract: Contract, auth_headers: dict
    ):
        response = await client.get(
            f"/api/clauses/contract/{analyzed_contract.id}?risk_level=medium",
            headers=auth_headers,
        )
        assert response.status_code == 200

    async def test_get_clause_summary(
        self, client: AsyncClient, analyzed_contract: Contract, auth_headers: dict
    ):
        response = await client.get(
            f"/api/clauses/contract/{analyzed_contract.id}/summary",
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    async def test_get_contract_entities(
        self, client: AsyncClient, analyzed_contract: Contract, auth_headers: dict
    ):
        response = await client.get(
            f"/api/clauses/contract/{analyzed_contract.id}/entities",
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    async def test_get_clauses_nonexistent_contract(
        self, client: AsyncClient, auth_headers: dict
    ):
        response = await client.get(
            "/api/clauses/contract/99999",
            headers=auth_headers,
        )
        assert response.status_code == 404


@pytest.mark.asyncio
class TestRiskRulesAPI:

    async def test_get_clause_types(self, client: AsyncClient, auth_headers: dict):
        response = await client.get("/api/risk-rules/clause-types", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 10
        for item in data:
            assert "type" in item
            assert "description" in item

    async def test_create_risk_rule(
        self, client: AsyncClient, test_user: User, test_team: Team, auth_headers: dict
    ):
        response = await client.post("/api/risk-rules/", json={
            "name": "Auto-renewal detection",
            "description": "Flags contracts with automatic renewal clauses",
            "clause_type": "termination",
            "pattern": "auto.*renew",
            "keywords": ["auto-renewal", "automatic renewal"],
            "risk_weight": 2.0,
            "severity": "medium",
        }, headers=auth_headers)
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Auto-renewal detection"
        assert data["severity"] == "medium"

    async def test_list_risk_rules(
        self, client: AsyncClient, test_user: User, test_team: Team, auth_headers: dict
    ):
        response = await client.get("/api/risk-rules/", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    async def test_create_rule_invalid_clause_type(
        self, client: AsyncClient, test_user: User, test_team: Team, auth_headers: dict
    ):
        response = await client.post("/api/risk-rules/", json={
            "name": "Bad rule",
            "clause_type": "nonexistent_type",
            "severity": "low",
        }, headers=auth_headers)
        assert response.status_code == 400


@pytest.mark.asyncio
class TestTeamsAPI:

    async def test_create_team(self, client: AsyncClient, auth_headers: dict):
        response = await client.post("/api/teams/", json={
            "name": "New Legal Team",
        }, headers=auth_headers)
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "New Legal Team"
        assert "slug" in data

    async def test_get_current_team(
        self, client: AsyncClient, test_user: User, test_team: Team, auth_headers: dict
    ):
        response = await client.get("/api/teams/current", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Test Team"
        assert "members" in data

    async def test_add_member(
        self, client: AsyncClient, test_user: User, test_team: Team,
        second_user: User, auth_headers: dict
    ):
        response = await client.post("/api/teams/current/members", json={
            "email": "second@example.com",
            "role": "member",
        }, headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == "second@example.com"

    async def test_add_nonexistent_member(
        self, client: AsyncClient, test_user: User, test_team: Team, auth_headers: dict
    ):
        response = await client.post("/api/teams/current/members", json={
            "email": "nobody@nowhere.com",
            "role": "member",
        }, headers=auth_headers)
        assert response.status_code == 404


@pytest.mark.asyncio
class TestComparisonAPI:

    async def test_compare_contracts(
        self, client: AsyncClient, analyzed_contract: Contract,
        db_session: AsyncSession, test_user: User, test_team: Team,
        auth_headers: dict,
    ):
        second_contract = Contract(
            title="Test Agreement v2",
            filename="test_v2.txt",
            file_path="./test_uploads/test_v2.txt",
            file_type="text/plain",
            file_size=100,
            uploaded_by=test_user.id,
            team_id=test_team.id,
            status="analyzed",
            version=2,
            raw_text="This is a different version of the contract with modified terms.",
        )
        db_session.add(second_contract)
        clause = Clause(
            contract_id=2,
            clause_type="termination",
            text="Different termination clause.",
            risk_score=4.0,
            risk_level="medium",
        )
        db_session.add(clause)
        await db_session.flush()

        response = await client.post("/api/comparison/", json={
            "contract_id_a": analyzed_contract.id,
            "contract_id_b": second_contract.id,
        }, headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert "overall_similarity" in data
        assert "clause_diffs" in data

    async def test_compare_unanalyzed_contract(
        self, client: AsyncClient, test_contract: Contract, auth_headers: dict
    ):
        response = await client.post("/api/comparison/", json={
            "contract_id_a": test_contract.id,
            "contract_id_b": test_contract.id,
        }, headers=auth_headers)
        assert response.status_code in (200, 400)


@pytest.mark.asyncio
class TestReportsAPI:

    async def test_generate_report_unanalyzed(
        self, client: AsyncClient, test_contract: Contract, auth_headers: dict
    ):
        response = await client.post("/api/reports/generate", json={
            "contract_id": test_contract.id,
        }, headers=auth_headers)
        assert response.status_code == 400

    async def test_generate_report_analyzed(
        self, client: AsyncClient, analyzed_contract: Contract, auth_headers: dict
    ):
        response = await client.post("/api/reports/generate", json={
            "contract_id": analyzed_contract.id,
        }, headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["contract_id"] == analyzed_contract.id
        assert "sections" in data

    async def test_generate_report_nonexistent(
        self, client: AsyncClient, auth_headers: dict
    ):
        response = await client.post("/api/reports/generate", json={
            "contract_id": 99999,
        }, headers=auth_headers)
        assert response.status_code == 404
