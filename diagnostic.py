from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List, Dict, Any

class DiagnosticSessionCreate(BaseModel):
    store_id: int

class TestResultResponse(BaseModel):
    id: int
    test_name: str
    category: str
    status: str
    score: Optional[float]
    message: Optional[str]
    details: Optional[Dict[str, Any]]
    created_at: datetime

    class Config:
        from_attributes = True

class DiagnosticSessionResponse(BaseModel):
    id: int
    store_id: int
    status: str
    started_at: datetime
    completed_at: Optional[datetime]
    overall_score: Optional[float]
    report_url: Optional[str]
    test_results: List[TestResultResponse] = []

    class Config:
        from_attributes = True
