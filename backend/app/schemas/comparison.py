from typing import Any, Dict, List, Optional
from pydantic import BaseModel


class DiffChunk(BaseModel):
    type: str  # "added", "removed", "unchanged", "modified"
    old_text: Optional[str] = None
    new_text: Optional[str] = None
    old_start: Optional[int] = None
    old_end: Optional[int] = None
    new_start: Optional[int] = None
    new_end: Optional[int] = None


class ClauseDiff(BaseModel):
    clause_type: str
    old_clause: Optional[Dict[str, Any]] = None
    new_clause: Optional[Dict[str, Any]] = None
    status: str  # "added", "removed", "modified", "unchanged"
    similarity_score: Optional[float] = None
    word_diffs: List[DiffChunk] = []
    impact_score: Optional[float] = None
    impact_level: Optional[str] = None


class ComparisonRequest(BaseModel):
    contract_id_a: int
    contract_id_b: int


class ComparisonResponse(BaseModel):
    contract_a_id: int
    contract_b_id: int
    contract_a_title: str
    contract_b_title: str
    overall_similarity: float
    total_changes: int
    additions: int
    deletions: int
    modifications: int
    clause_diffs: List[ClauseDiff] = []
    word_level_diffs: List[DiffChunk] = []
    impact_summary: Dict[str, Any] = {}
    risk_delta: Optional[Dict[str, Any]] = None


class ChangeImpact(BaseModel):
    severity: str  # "low", "medium", "high", "critical"
    category: str
    description: str
    affected_clauses: List[str] = []
    risk_change: Optional[float] = None
