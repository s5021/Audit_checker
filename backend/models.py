from pydantic import BaseModel
from typing import Optional

class ChecklistItem(BaseModel):
    id: str
    item: str
    category: str

class ChecklistResponse(BaseModel):
    domain: str
    items: list[ChecklistItem]
    total: int

class ComplianceResult(BaseModel):
    item_id: str
    item: str
    status: str
    source_documents: list[str] = []
    evidence: Optional[str] = None
    suggestion: Optional[str] = None
    confidence: float
    coverage: str = "none"

class AnalysisResponse(BaseModel):
    domain: str
    total_items: int
    compliant: int
    non_compliant: int
    partial: int
    compliance_percentage: float
    results: list[ComplianceResult]
    processing_time_seconds: float

class InfraComparisonResponse(BaseModel):
    summary: str
    total_items: dict
    common_requirements: list[str]
    unique_to: dict
    key_differences: list[str]
    recommendations: list[str]    