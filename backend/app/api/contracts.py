import os
import uuid
import math
from typing import Optional

from fastapi import APIRouter, Depends, File, HTTPException, Query, Request, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.contract import (
    ContractCreate,
    ContractDetailResponse,
    ContractListResponse,
    ContractResponse,
    ContractUpdate,
)
from app.services.contract_service import ContractService
from app.core.audit import AuditActions, log_action

router = APIRouter()

ALLOWED_CONTENT_TYPES = {
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "text/plain",
    "application/msword",
}


@router.post("/upload", response_model=ContractResponse, status_code=status.HTTP_201_CREATED)
async def upload_contract(
    request: Request,
    file: UploadFile = File(...),
    title: Optional[str] = None,
    parent_id: Optional[int] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file provided")

    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in {".pdf", ".docx", ".doc", ".txt"}:
        raise HTTPException(
            status_code=415,
            detail=f"Unsupported file type '{ext}'. Supported: .pdf, .docx, .doc, .txt",
        )

    content = await file.read()
    file_size = len(content)

    if file_size > settings.max_file_size_bytes:
        raise HTTPException(
            status_code=413,
            detail=f"File exceeds maximum size of {settings.MAX_FILE_SIZE_MB}MB",
        )

    upload_dir = os.path.join(settings.UPLOAD_DIR, str(current_user.team_id or "personal"))
    os.makedirs(upload_dir, exist_ok=True)

    unique_name = f"{uuid.uuid4().hex}{ext}"
    file_path = os.path.join(upload_dir, unique_name)

    with open(file_path, "wb") as f:
        f.write(content)

    contract_title = title or os.path.splitext(file.filename)[0]

    try:
        raw_text = ContractService.extract_text_from_file(file_path, file.content_type or "")
    except Exception:
        raw_text = None

    contract = await ContractService.create_contract(
        db,
        title=contract_title,
        filename=file.filename,
        file_path=file_path,
        file_type=ext.lstrip("."),
        file_size=file_size,
        uploaded_by=current_user.id,
        team_id=current_user.team_id,
        parent_id=parent_id,
        raw_text=raw_text,
    )

    await log_action(
        db, current_user.id, AuditActions.CONTRACT_UPLOAD, "contract", contract.id,
        details={"filename": file.filename, "file_size": file_size},
        ip_address=request.client.host if request.client else None,
    )

    return ContractResponse.model_validate(contract)


@router.get("/", response_model=ContractListResponse)
async def list_contracts(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: Optional[str] = None,
    search: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    contracts, total = await ContractService.list_contracts(
        db, current_user, page=page, page_size=page_size,
        status=status, search=search,
    )

    return ContractListResponse(
        items=[ContractResponse.model_validate(c) for c in contracts],
        total=total,
        page=page,
        page_size=page_size,
        pages=math.ceil(total / page_size) if total > 0 else 0,
    )


@router.get("/dashboard")
async def get_dashboard(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    stats = await ContractService.get_dashboard_stats(db, current_user)
    recent = stats.pop("recent_contracts", [])
    stats["recent_contracts"] = [
        ContractResponse.model_validate(c) for c in recent
    ]
    return stats


@router.get("/{contract_id}", response_model=ContractDetailResponse)
async def get_contract(
    contract_id: int,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    contract = await ContractService.get_contract(db, contract_id, current_user)
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")

    await log_action(
        db, current_user.id, AuditActions.CONTRACT_VIEW, "contract", contract_id,
        ip_address=request.client.host if request.client else None,
    )

    clause_count = len(contract.clauses) if contract.clauses else 0
    entity_count = len(contract.entities) if contract.entities else 0

    response = ContractDetailResponse(
        **ContractResponse.model_validate(contract).model_dump(),
        raw_text=contract.raw_text,
        metadata_json=contract.metadata_json,
        clause_count=clause_count,
        entity_count=entity_count,
    )
    return response


@router.put("/{contract_id}", response_model=ContractResponse)
async def update_contract(
    contract_id: int,
    data: ContractUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    contract = await ContractService.get_contract(db, contract_id, current_user)
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")

    updated = await ContractService.update_contract(db, contract, title=data.title)
    return ContractResponse.model_validate(updated)


@router.delete("/{contract_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_contract(
    contract_id: int,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    contract = await ContractService.get_contract(db, contract_id, current_user)
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")

    await ContractService.delete_contract(db, contract)

    await log_action(
        db, current_user.id, AuditActions.CONTRACT_DELETE, "contract", contract_id,
        ip_address=request.client.host if request.client else None,
    )


@router.get("/{contract_id}/versions")
async def get_contract_versions(
    contract_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    contract = await ContractService.get_contract(db, contract_id, current_user)
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")

    versions = await ContractService.get_contract_versions(db, contract_id)
    return [ContractResponse.model_validate(v) for v in versions]
