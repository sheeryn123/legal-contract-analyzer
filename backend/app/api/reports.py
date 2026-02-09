import os
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.report import ReportRequest, ReportResponse, ReportSection
from app.services.contract_service import ContractService
from app.services.report_service import ReportService
from app.core.audit import AuditActions, log_action

router = APIRouter()


@router.post("/generate", response_model=ReportResponse)
async def generate_report(
    data: ReportRequest,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    contract = await ContractService.get_contract(db, data.contract_id, current_user)
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")

    if contract.status != "analyzed":
        raise HTTPException(
            status_code=400,
            detail="Contract must be analyzed before generating a report",
        )

    clauses = await ContractService.get_contract_clauses(db, contract.id)

    analysis_result = {
        "contract_id": contract.id,
        "summary": contract.summary or "",
        "overall_risk_score": contract.overall_risk_score or 0,
        "risk_level": contract.risk_level or "low",
        "clauses": [
            {
                "clause_type": c.clause_type,
                "title": c.title,
                "text": c.text,
                "section_number": c.section_number,
                "risk_score": c.risk_score,
                "risk_level": c.risk_level,
                "risk_factors": c.risk_factors,
            }
            for c in clauses
        ],
        "entities": [],
        "risk_details": contract.metadata_json or {},
        "recommendations": (contract.metadata_json or {}).get("recommendations", []),
    }

    if data.include_entities:
        from sqlalchemy import select
        from app.models.clause import Entity
        entities_result = await db.execute(
            select(Entity).where(Entity.contract_id == contract.id)
        )
        entities = entities_result.scalars().all()
        analysis_result["entities"] = [
            {
                "entity_type": e.entity_type,
                "text": e.text,
                "start_char": e.start_char,
                "end_char": e.end_char,
                "confidence": e.confidence,
            }
            for e in entities
        ]

    report_service = ReportService()

    try:
        file_path = report_service.generate_analysis_report(
            contract_title=contract.title,
            contract_id=contract.id,
            analysis_result=analysis_result,
            include_clauses=data.include_clauses,
            include_entities=data.include_entities,
            include_risk_analysis=data.include_risk_analysis,
            include_recommendations=data.include_recommendations,
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Report generation failed: {str(e)}",
        )

    await log_action(
        db, current_user.id, AuditActions.REPORT_GENERATE, "report",
        contract.id,
        details={"format": data.format},
        ip_address=request.client.host if request.client else None,
    )

    sections = []
    if data.include_risk_analysis:
        sections.append(ReportSection(
            title="Risk Analysis",
            content=f"Overall risk: {contract.risk_level} ({contract.overall_risk_score}/10)",
        ))
    if data.include_clauses:
        sections.append(ReportSection(
            title="Clauses",
            content=f"{len(clauses)} clauses identified",
        ))

    return ReportResponse(
        contract_id=contract.id,
        contract_title=contract.title,
        generated_at=datetime.now(timezone.utc),
        sections=sections,
        download_url=f"/api/reports/download/{os.path.basename(file_path)}",
        file_path=file_path,
    )


@router.get("/download/{filename}")
async def download_report(
    filename: str,
    current_user: User = Depends(get_current_user),
):
    from app.config import settings
    file_path = os.path.join(settings.UPLOAD_DIR, "reports", filename)

    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Report file not found")

    return FileResponse(
        file_path,
        media_type="application/pdf",
        filename=filename,
    )
