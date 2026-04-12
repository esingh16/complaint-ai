from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum


class SeverityLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ComplianceRisk(str, Enum):
    MINIMAL = "minimal"
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    SEVERE = "severe"


class ComplaintInput(BaseModel):
    complaint_id: Optional[str] = None
    narrative: str = Field(..., min_length=10, description="The raw complaint text")
    product: Optional[str] = None
    submitted_via: Optional[str] = None
    state: Optional[str] = None
    company: Optional[str] = None
    date_received: Optional[str] = None


class ClassificationResult(BaseModel):
    product: str
    sub_product: Optional[str] = None
    issue: str
    sub_issue: Optional[str] = None
    severity: SeverityLevel
    compliance_risk: ComplianceRisk
    confidence: float
    reasoning: str


class RootCauseResult(BaseModel):
    primary_cause: str
    contributing_factors: List[str]
    systemic_issue: bool
    pattern_indicators: List[str]
    reasoning: str


class RoutingResult(BaseModel):
    primary_team: str
    escalation_required: bool
    escalation_reason: Optional[str] = None
    secondary_teams: List[str]
    priority_level: int  # 1-5
    sla_hours: int
    reasoning: str


class ResolutionPlan(BaseModel):
    immediate_steps: List[str]
    remediation_steps: List[str]
    customer_response: str
    regulatory_notes: Optional[str] = None
    preventive_recommendations: List[str]
    estimated_resolution_days: int
    reasoning: str


class ComplaintAnalysis(BaseModel):
    complaint_id: str
    narrative: str
    classification: ClassificationResult
    root_cause: RootCauseResult
    routing: RoutingResult
    resolution: ResolutionPlan
    processing_time_ms: float
    model_used: str


class BatchComplaintInput(BaseModel):
    complaints: List[ComplaintInput]


class MetricsResponse(BaseModel):
    total_processed: int
    avg_processing_time_ms: float
    severity_distribution: dict
    compliance_risk_distribution: dict
    team_routing_distribution: dict
    top_issues: List[dict]
    escalation_rate: float
