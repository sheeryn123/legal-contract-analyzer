from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel


class ClauseBase(BaseModel):
    clause_type: str
    title: Optional[str] = None
    text: str
    start_char: Optional[int] = None
    end_char: Optional[int] = None
    section_number: Optional[str] = None


class ClauseResponse(ClauseBase):
    id: int
    contract_id: int
    risk_score: Optional[float] = None
    risk_level: Optional[str] = None
    risk_factors: Optional[List[Dict[str, Any]]] = None
    entities: Optional[List[Dict[str, Any]]] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class EntityBase(BaseModel):
    entity_type: str
    text: str
    start_char: Optional[int] = None
    end_char: Optional[int] = None
    confidence: Optional[float] = None


class EntityResponse(EntityBase):
    id: int
    contract_id: int
    metadata_json: Optional[Dict[str, Any]] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class AnalysisResponse(BaseModel):
    contract_id: int
    status: str
    overall_risk_score: Optional[float] = None
    risk_level: Optional[str] = None
    summary: Optional[str] = None
    clauses: List[ClauseResponse] = []
    entities: List[EntityResponse] = []
    metadata: Optional[Dict[str, Any]] = None


class ClauseTypeCount(BaseModel):
    clause_type: str
    count: int
    avg_risk_score: Optional[float] = None
