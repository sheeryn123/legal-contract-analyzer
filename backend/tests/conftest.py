import asyncio
import os
from typing import AsyncGenerator, Generator

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

os.environ["APP_ENV"] = "testing"
os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///./test.db"
os.environ["DATABASE_URL_SYNC"] = "sqlite:///./test.db"
os.environ["SECRET_KEY"] = "test-secret-key"
os.environ["JWT_SECRET_KEY"] = "test-jwt-secret"
os.environ["REDIS_URL"] = "redis://localhost:6379/15"
os.environ["CELERY_BROKER_URL"] = "redis://localhost:6379/14"
os.environ["CELERY_RESULT_BACKEND"] = "redis://localhost:6379/13"
os.environ["UPLOAD_DIR"] = "./test_uploads"

from app.database import Base, get_db
from app.main import app
from app.core.security import create_access_token, hash_password
from app.models.user import User
from app.models.team import Team, TeamMember
from app.models.contract import Contract
from app.models.clause import Clause, Entity
from app.models.risk_rule import RiskRule
from app.models.audit_log import AuditLog

TEST_DB_URL = "sqlite+aiosqlite:///./test.db"

engine = create_async_engine(TEST_DB_URL, echo=False)
TestSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(autouse=True)
async def setup_database():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    async with TestSessionLocal() as session:
        yield session
        await session.rollback()


@pytest_asyncio.fixture
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac

    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def test_user(db_session: AsyncSession) -> User:
    user = User(
        email="test@example.com",
        hashed_password=hash_password("testpassword123"),
        full_name="Test User",
        is_active=True,
        role="owner",
    )
    db_session.add(user)
    await db_session.flush()
    return user


@pytest_asyncio.fixture
async def test_team(db_session: AsyncSession, test_user: User) -> Team:
    team = Team(name="Test Team", slug="test-team")
    db_session.add(team)
    await db_session.flush()

    test_user.team_id = team.id
    membership = TeamMember(team_id=team.id, user_id=test_user.id, role="owner")
    db_session.add(membership)
    await db_session.flush()
    return team


@pytest_asyncio.fixture
async def auth_headers(test_user: User) -> dict:
    token = create_access_token({"sub": str(test_user.id), "email": test_user.email})
    return {"Authorization": f"Bearer {token}"}


@pytest_asyncio.fixture
async def second_user(db_session: AsyncSession) -> User:
    user = User(
        email="second@example.com",
        hashed_password=hash_password("secondpass123"),
        full_name="Second User",
        is_active=True,
        role="member",
    )
    db_session.add(user)
    await db_session.flush()
    return user


@pytest_asyncio.fixture
async def test_contract(
    db_session: AsyncSession, test_user: User, test_team: Team
) -> Contract:
    os.makedirs("./test_uploads", exist_ok=True)
    file_path = "./test_uploads/test_contract.txt"
    with open(file_path, "w") as f:
        f.write(SAMPLE_CONTRACT_TEXT)

    contract = Contract(
        title="Test Service Agreement",
        filename="test_contract.txt",
        file_path=file_path,
        file_type="text/plain",
        file_size=len(SAMPLE_CONTRACT_TEXT),
        uploaded_by=test_user.id,
        team_id=test_team.id,
        status="uploaded",
        version=1,
        raw_text=SAMPLE_CONTRACT_TEXT,
    )
    db_session.add(contract)
    await db_session.flush()
    return contract


@pytest_asyncio.fixture
async def analyzed_contract(
    db_session: AsyncSession, test_contract: Contract
) -> Contract:
    test_contract.status = "analyzed"
    test_contract.overall_risk_score = 5.5
    test_contract.risk_level = "medium"
    test_contract.summary = "Test contract analysis summary"
    test_contract.metadata_json = {
        "recommendations": [
            {
                "clause_type": "liability",
                "priority": "high",
                "issue": "Unlimited liability",
                "explanation": "No cap on liability",
                "suggestion": "Add a liability cap",
            }
        ]
    }
    await db_session.flush()

    clauses = [
        Clause(
            contract_id=test_contract.id,
            clause_type="termination",
            title="Termination",
            text="Either party may terminate this Agreement upon 30 days written notice.",
            start_char=0,
            end_char=70,
            section_number="1",
            risk_score=3.0,
            risk_level="medium",
            risk_factors=[{"name": "Short notice period", "severity": "medium"}],
        ),
        Clause(
            contract_id=test_contract.id,
            clause_type="liability",
            title="Limitation of Liability",
            text="The total aggregate liability shall not exceed the fees paid in the prior 12 months.",
            start_char=71,
            end_char=160,
            section_number="2",
            risk_score=5.0,
            risk_level="medium",
            risk_factors=[{"name": "Liability cap", "severity": "medium"}],
        ),
        Clause(
            contract_id=test_contract.id,
            clause_type="confidentiality",
            title="Confidentiality",
            text="Each party shall maintain the confidentiality of all proprietary information.",
            start_char=161,
            end_char=240,
            section_number="3",
            risk_score=2.0,
            risk_level="low",
            risk_factors=[],
        ),
    ]
    for c in clauses:
        db_session.add(c)
    await db_session.flush()

    entities = [
        Entity(
            contract_id=test_contract.id,
            entity_type="ORGANIZATION",
            text="Acme Corp",
            start_char=10,
            end_char=19,
            confidence=0.9,
        ),
        Entity(
            contract_id=test_contract.id,
            entity_type="DATE",
            text="January 1, 2026",
            start_char=50,
            end_char=65,
            confidence=0.95,
        ),
    ]
    for e in entities:
        db_session.add(e)
    await db_session.flush()

    return test_contract


SAMPLE_CONTRACT_TEXT = """
MASTER SERVICE AGREEMENT

This Master Service Agreement ("Agreement") is entered into as of January 1, 2026,
by and between Acme Corp ("Company") and Beta LLC ("Contractor").

1. TERM AND TERMINATION

1.1 Term. This Agreement shall commence on the Effective Date and continue for a
period of twelve (12) months, unless earlier terminated as provided herein.

1.2 Termination for Convenience. Either party may terminate this Agreement upon
thirty (30) days prior written notice to the other party.

1.3 Termination for Cause. Either party may terminate this Agreement immediately
upon written notice if the other party materially breaches any provision of this
Agreement and fails to cure such breach within fifteen (15) days after receiving
written notice thereof.

2. COMPENSATION AND PAYMENT

2.1 Fees. Company shall pay Contractor a fee of $10,000 per month for services
rendered under this Agreement.

2.2 Payment Terms. Invoices shall be due and payable within thirty (30) days of
receipt. Late payments shall accrue interest at a rate of 1.5% per month.

3. CONFIDENTIALITY

3.1 Confidential Information. Each party agrees to maintain the confidentiality of
all proprietary information disclosed by the other party during the term of this
Agreement and for a period of two (2) years following termination.

3.2 Exceptions. Confidential Information shall not include information that: (a) is
or becomes publicly available without breach of this Agreement; (b) was known to the
receiving party prior to disclosure; (c) is independently developed without use of
the disclosing party's Confidential Information.

4. LIMITATION OF LIABILITY

4.1 Cap on Liability. The total aggregate liability of either party under this
Agreement shall not exceed the total fees paid or payable in the twelve (12) month
period immediately preceding the event giving rise to the claim.

4.2 Exclusion of Damages. In no event shall either party be liable for any indirect,
incidental, special, consequential, or punitive damages.

5. INDEMNIFICATION

5.1 By Contractor. Contractor shall indemnify, defend, and hold harmless Company
from and against any and all claims, damages, losses, costs, and expenses arising
from Contractor's negligence or willful misconduct.

5.2 By Company. Company shall indemnify, defend, and hold harmless Contractor from
and against any and all third-party claims arising from Company's use of the
deliverables in violation of applicable law.

6. INTELLECTUAL PROPERTY

6.1 Ownership. All work product created by Contractor under this Agreement shall be
considered work-for-hire and shall be the exclusive property of Company.

6.2 Pre-Existing IP. Contractor retains all rights to pre-existing intellectual
property. Contractor grants Company a non-exclusive, perpetual license to use any
pre-existing IP incorporated into the deliverables.

7. NON-COMPETE

7.1 During the term of this Agreement and for a period of one (1) year following
termination, Contractor shall not directly or indirectly compete with Company in
the same market within the United States.

8. GOVERNING LAW AND DISPUTE RESOLUTION

8.1 Governing Law. This Agreement shall be governed by and construed in accordance
with the laws of the State of Delaware.

8.2 Arbitration. Any disputes arising under this Agreement shall be resolved through
binding arbitration in Wilmington, Delaware.

9. GENERAL PROVISIONS

9.1 Assignment. Neither party may assign this Agreement without the prior written
consent of the other party.

9.2 Force Majeure. Neither party shall be liable for any failure or delay in
performance due to causes beyond its reasonable control, including acts of God,
war, pandemic, or government action.

9.3 Entire Agreement. This Agreement constitutes the entire agreement between the
parties and supersedes all prior agreements and understandings.
""".strip()
