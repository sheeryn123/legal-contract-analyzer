from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.comparison import ComparisonRequest, ComparisonResponse
from app.services.comparison_service import ComparisonService
from app.services.contract_service import ContractService
from app.core.audit import AuditActions, log_action

router = APIRouter()


@router.post("/", response_model=ComparisonResponse)
async def compare_contracts(
    data: ComparisonRequest,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    contract_a = await ContractService.get_contract(db, data.contract_id_a, current_user)
    if not contract_a:
        raise HTTPException(status_code=404, detail=f"Contract {data.contract_id_a} not found")

    contract_b = await ContractService.get_contract(db, data.contract_id_b, current_user)
    if not contract_b:
        raise HTTPException(status_code=404, detail=f"Contract {data.contract_id_b} not found")

    if not contract_a.raw_text:
        raise HTTPException(
            status_code=400,
            detail=f"Contract {data.contract_id_a} has no extracted text. Analyze it first.",
        )
    if not contract_b.raw_text:
        raise HTTPException(
            status_code=400,
            detail=f"Contract {data.contract_id_b} has no extracted text. Analyze it first.",
        )

    clauses_a = await ContractService.get_contract_clauses(db, contract_a.id)
    clauses_b = await ContractService.get_contract_clauses(db, contract_b.id)

    clauses_a_dicts = [
        {
            "clause_type": c.clause_type,
            "title": c.title,
            "text": c.text,
            "risk_score": c.risk_score,
            "risk_level": c.risk_level,
            "section_number": c.section_number,
        }
        for c in clauses_a
    ]
    clauses_b_dicts = [
        {
            "clause_type": c.clause_type,
            "title": c.title,
            "text": c.text,
            "risk_score": c.risk_score,
            "risk_level": c.risk_level,
            "section_number": c.section_number,
        }
        for c in clauses_b
    ]

    service = ComparisonService()
    result = service.compare_contracts(
        contract_a.raw_text,
        contract_b.raw_text,
        clauses_a_dicts,
        clauses_b_dicts,
    )

    await log_action(
        db, current_user.id, AuditActions.CONTRACT_COMPARE, "contract",
        contract_a.id,
        details={
            "contract_a_id": contract_a.id,
            "contract_b_id": contract_b.id,
            "overall_similarity": result["overall_similarity"],
        },
        ip_address=request.client.host if request.client else None,
    )

    return ComparisonResponse(
        contract_a_id=contract_a.id,
        contract_b_id=contract_b.id,
        contract_a_title=contract_a.title,
        contract_b_title=contract_b.title,
        overall_similarity=result["overall_similarity"],
        total_changes=result["total_changes"],
        additions=result["additions"],
        deletions=result["deletions"],
        modifications=result["modifications"],
        clause_diffs=result["clause_diffs"],
        word_level_diffs=result.get("word_level_diffs", [])[:200],
        impact_summary=result["impact_summary"],
        risk_delta=result["risk_delta"],
    )
