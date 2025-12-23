# backend/audit_trace/trace_schema.py

from typing import List, Dict
from pydantic import BaseModel
from datetime import datetime, timezone

# Evidence attached to each finding
class Evidence(BaseModel):
    type: str              # e.g., 'log', 'screenshot', 'system_output'
    reference: str         # file path or URL
    description: str = None

# Individual finding in audit
class Finding(BaseModel):
    id: str
    title: str
    description: str
    severity: str                 # Low / Medium / High / Critical
    business_impact: str = None
    fix_effort: str = None        # Low / Medium / High
    remediation: str = None
    framework_mappings: Dict[str, List[str]] = {}  # e.g., {"ISO27001": ["A.5.1.1"]}
    ai_reasoning: str = None
    evidence: List[Evidence] = []

# Metadata about the audit
class AuditMetadata(BaseModel):
    audit_id: str
    timestamp: datetime = datetime.now(timezone.utc)  # timezone-aware default
    scope: str
    executed_by: str = None       # user or system

# Full audit trace
class AuditTrace(BaseModel):
    metadata: AuditMetadata
    overall_risk_score: float
    overall_risk_level: str       # Low / Medium / High
    findings: List[Finding]
    dashboard_metrics: Dict[str, float] = {}    # counts, KPIs
    compliance_score: float = None
    control_status: Dict[str, str] = {}         # e.g., {"ISO27001_A.5.1.1": "Pass"}
