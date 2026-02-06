import asyncio
import logging
from typing import Dict, List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

from app.config import settings
from app.models.contract import Contract
from app.models.risk_rule import RiskRule
from app.services.analysis_service import AnalysisService
from app.services.contract_service import ContractService
from app.tasks import celery_app

logger = logging.getLogger(__name__)


def get_async_session():
    engine = create_async_engine(settings.DATABASE_URL, pool_size=5)
    return async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


@celery_app.task(bind=True, name="analyze_contract", max_retries=3)
def analyze_contract_task(self, contract_id: int, user_id: int):
    """Celery task to analyze a contract asynchronously."""
    try:
        result = asyncio.get_event_loop().run_until_complete(
            _run_analysis(contract_id, user_id)
        )
        return result
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            result = loop.run_until_complete(_run_analysis(contract_id, user_id))
            return result
        finally:
            loop.close()
    except Exception as exc:
        logger.error(f"Analysis failed for contract {contract_id}: {exc}")
        asyncio.get_event_loop().run_until_complete(
            _mark_failed(contract_id, str(exc))
        )
        raise self.retry(exc=exc, countdown=60)


async def _run_analysis(contract_id: int, user_id: int) -> Dict:
    session_factory = get_async_session()

    async with session_factory() as db:
        try:
            result = await db.execute(
                select(Contract).where(Contract.id == contract_id)
            )
            contract = result.scalar_one_or_none()
            if not contract:
                raise ValueError(f"Contract {contract_id} not found")

            contract.status = "processing"
            await db.flush()
            await db.commit()

            custom_rules = await _get_custom_rules(db, contract.team_id)

            service = AnalysisService(custom_risk_rules=custom_rules)
            analysis_result = await service.analyze_contract(db, contract)
            await db.commit()

            logger.info(
                f"Analysis completed for contract {contract_id}: "
                f"risk_score={analysis_result.get('overall_risk_score')}"
            )
            return {
                "contract_id": contract_id,
                "status": "analyzed",
                "overall_risk_score": analysis_result.get("overall_risk_score"),
                "risk_level": analysis_result.get("risk_level"),
            }

        except Exception as e:
            await db.rollback()
            logger.error(f"Analysis error for contract {contract_id}: {e}")
            raise


async def _mark_failed(contract_id: int, error_message: str):
    session_factory = get_async_session()
    async with session_factory() as db:
        try:
            result = await db.execute(
                select(Contract).where(Contract.id == contract_id)
            )
            contract = result.scalar_one_or_none()
            if contract:
                contract.status = "failed"
                contract.metadata_json = contract.metadata_json or {}
                contract.metadata_json["error"] = error_message
                await db.commit()
        except Exception:
            await db.rollback()


async def _get_custom_rules(
    db: AsyncSession, team_id: Optional[int]
) -> List[Dict]:
    query = select(RiskRule).where(RiskRule.is_active == True)
    if team_id:
        query = query.where(
            (RiskRule.team_id == team_id) | (RiskRule.team_id.is_(None))
        )
    else:
        query = query.where(RiskRule.team_id.is_(None))

    result = await db.execute(query)
    rules = result.scalars().all()

    return [
        {
            "name": r.name,
            "description": r.description,
            "clause_type": r.clause_type,
            "pattern": r.pattern,
            "keywords": r.keywords or [],
            "risk_weight": r.risk_weight,
            "severity": r.severity,
        }
        for r in rules
    ]


@celery_app.task(name="batch_analyze", max_retries=1)
def batch_analyze_task(contract_ids: List[int], user_id: int):
    """Analyze multiple contracts in sequence."""
    results = []
    for cid in contract_ids:
        try:
            result = analyze_contract_task(cid, user_id)
            results.append(result)
        except Exception as e:
            results.append({"contract_id": cid, "status": "failed", "error": str(e)})
    return results
