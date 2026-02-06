from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel


class ReportRequest(BaseModel):
    contract_id: int
    include_clauses: bool = True
    include_entities: bool = True
    include_risk_analysis: bool = True
    include_recommendations: bool = True
    format: str = "pdf"


class ReportSection(BaseModel):
    title: str
    content: str
    data: Optional[Dict[str, Any]] = None


class ReportResponse(BaseModel):
    contract_id: int
    contract_title: str
    generated_at: datetime
    sections: List[ReportSection] = []
    download_url: Optional[str] = None
    file_path: Optional[str] = None


class ReportListItem(BaseModel):
    id: int
    contract_id: int
    contract_title: str
    generated_at: datetime
    format: str
    download_url: Optional[str] = None
