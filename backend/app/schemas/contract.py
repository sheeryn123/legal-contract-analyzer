from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class ContractBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=500)


class ContractCreate(ContractBase):
    pass


class ContractUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=500)


class ContractResponse(ContractBase):
    id: int
    filename: str
    file_type: str
    file_size: int
    status: str
    version: int
    parent_id: Optional[int] = None
    uploaded_by: int
    team_id: Optional[int] = None
    overall_risk_score: Optional[float] = None
    risk_level: Optional[str] = None
    summary: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class ContractDetailResponse(ContractResponse):
    raw_text: Optional[str] = None
    metadata_json: Optional[Dict[str, Any]] = None
    clause_count: Optional[int] = 0
    entity_count: Optional[int] = 0


class ContractListResponse(BaseModel):
    items: List[ContractResponse]
    total: int
    page: int
    page_size: int
    pages: int


class ContractVersionResponse(BaseModel):
    id: int
    contract_id: int
    version_number: int
    changes_summary: Optional[str] = None
    change_count: int = 0
    created_at: datetime

    model_config = {"from_attributes": True}


class ContractStatusUpdate(BaseModel):
    status: str = Field(..., pattern="^(uploaded|processing|analyzed|failed)$")
