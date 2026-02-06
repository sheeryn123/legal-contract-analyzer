from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.contract import Contract
from app.models.risk_rule import RiskRule
from app.models.user import User
from app.schemas.clause import AnalysisResponse
from app.services.analysis_service import AnalysisService
from app.services.contract_service import ContractService
from app.core.audit import AuditActions, log_action

router = APIRouter()


@router.post("/{contract_id}/analyze", response_model=AnalysisResponse)
async def analyze_contract(
    contract_id: int,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    contract = await ContractService.get_contract(db, contract_id, current_user)
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")

    if contract.status == "processing":
        raise HTTPException(status_code=409, detail="Contract is already being processed")

    await ContractService.update_contract(db, contract, status="processing")

    custom_rules = []
    if current_user.team_id:
        rules_result = await db.execute(
            select(RiskRule).where(
                RiskRule.team_id == current_user.team_id,
                RiskRule.is_active == True,
            )
        )
        for rule in rules_result.scalars().all():
            custom_rules.append({
                "name": rule.name,
                "clause_type": rule.clause_type,
                "pattern": rule.pattern,
                "keywords": rule.keywords or [],
                "risk_weight": rule.risk_weight,
                "severity": rule.severity,
                "description": rule.description,
            })

    try:
        service = AnalysisService(custom_risk_rules=custom_rules)
        result = await service.analyze_contract(db, contract)
    except Exception as e:
        await ContractService.update_contract(db, contract, status="failed")
        raise HTTPException(
            status_code=500,
            detail=f"Analysis failed: {str(e)}",
        )

    await log_action(
        db, current_user.id, AuditActions.CONTRACT_ANALYZE, "contract", contract_id,
        details={"risk_level": result.get("risk_level"), "risk_score": result.get("overall_risk_score")},
        ip_address=request.client.host if request.client else None,
    )

    return AnalysisResponse(
        contract_id=result["contract_id"],
        status=result["status"],
        overall_risk_score=result.get("overall_risk_score"),
        risk_level=result.get("risk_level"),
        summary=result.get("summary"),
        clauses=result.get("clauses", []),
        entities=result.get("entities", []),
        metadata=result.get("metadata"),
    )


@router.get("/{contract_id}/results")
async def get_analysis_results(
    contract_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    contract = await ContractService.get_contract(db, contract_id, current_user)
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")

    if contract.status != "analyzed":
        raise HTTPException(
            status_code=400,
            detail=f"Contract has not been analyzed yet. Current status: {contract.status}",
        )

    clauses = await ContractService.get_contract_clauses(db, contract_id)

    return {
        "contract_id": contract.id,
        "title": contract.title,
        "status": contract.status,
        "overall_risk_score": contract.overall_risk_score,
        "risk_level": contract.risk_level,
        "summary": contract.summary,
        "metadata": contract.metadata_json,
        "clauses": [
            {
                "id": c.id,
                "clause_type": c.clause_type,
                "title": c.title,
                "text": c.text,
                "start_char": c.start_char,
                "end_char": c.end_char,
                "section_number": c.section_number,
                "risk_score": c.risk_score,
                "risk_level": c.risk_level,
                "risk_factors": c.risk_factors,
            }
            for c in clauses
        ],
    }


@router.get("/{contract_id}/risk-summary")
async def get_risk_summary(
    contract_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    contract = await ContractService.get_contract(db, contract_id, current_user)
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")

    clauses = await ContractService.get_contract_clauses(db, contract_id)

    severity_counts = {"critical": 0, "high": 0, "medium": 0, "low": 0}
    clause_risk_distribution = {}
    top_risks = []

    for clause in clauses:
        risk_level = clause.risk_level or "low"
        if risk_level in severity_counts:
            severity_counts[risk_level] += 1

        clause_type = clause.clause_type
        clause_risk_distribution[clause_type] = max(
            clause_risk_distribution.get(clause_type, 0),
            clause.risk_score or 0,
        )

        if risk_level in ("high", "critical"):
            top_risks.append({
                "clause_type": clause_type,
                "text_preview": clause.text[:200] if clause.text else "",
                "risk_score": clause.risk_score,
                "risk_level": risk_level,
                "factors": clause.risk_factors or [],
            })

    top_risks.sort(key=lambda r: r.get("risk_score", 0) or 0, reverse=True)

    return {
        "overall_score": contract.overall_risk_score or 0,
        "risk_level": contract.risk_level or "low",
        "total_issues": sum(severity_counts.values()),
        "critical_count": severity_counts["critical"],
        "high_count": severity_counts["high"],
        "medium_count": severity_counts["medium"],
        "low_count": severity_counts["low"],
        "top_risks": top_risks[:5],
        "clause_risk_distribution": clause_risk_distribution,
    }
