from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class RiskRuleBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    clause_type: Optional[str] = None
    pattern: Optional[str] = None
    keywords: Optional[List[str]] = None
    risk_weight: float = Field(default=1.0, ge=0.0, le=10.0)
    severity: str = Field(default="medium", pattern="^(low|medium|high|critical)$")
    is_active: bool = True


class RiskRuleCreate(RiskRuleBase):
    pass


class RiskRuleUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    clause_type: Optional[str] = None
    pattern: Optional[str] = None
    keywords: Optional[List[str]] = None
    risk_weight: Optional[float] = Field(None, ge=0.0, le=10.0)
    severity: Optional[str] = Field(None, pattern="^(low|medium|high|critical)$")
    is_active: Optional[bool] = None


class RiskRuleResponse(RiskRuleBase):
    id: int
    team_id: Optional[int] = None
    created_by: Optional[int] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class RiskScoreResponse(BaseModel):
    id: int
    contract_id: int
    clause_id: Optional[int] = None
    rule_id: Optional[int] = None
    score: float
    severity: str
    explanation: Optional[str] = None
    matched_text: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class RiskSummary(BaseModel):
    overall_score: float
    risk_level: str
    total_issues: int
    critical_count: int
    high_count: int
    medium_count: int
    low_count: int
    top_risks: List[Dict[str, Any]] = []
    clause_risk_distribution: Dict[str, float] = {}


class RiskBreakdown(BaseModel):
    clause_type: str
    clause_text_preview: str
    risk_score: float
    risk_level: str
    factors: List[str] = []
