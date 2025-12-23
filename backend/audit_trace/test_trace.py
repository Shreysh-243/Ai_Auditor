# backend/audit_trace/test_trace.py

from backend.audit_trace.trace_schema import AuditTrace, AuditMetadata, Finding, Evidence
from datetime import datetime, timezone
import uuid

# 1️⃣ Create metadata for this audit
metadata = AuditMetadata(
    audit_id=str(uuid.uuid4()),
    timestamp=datetime.now(timezone.utc),  # ✅ timezone-aware datetime
    scope="Sample Audit",
    executed_by="AI-Auditor"
)

# 2️⃣ Create a sample finding
finding = Finding(
    id="F001",
    title="Test Vulnerability",
    description="Sample description",
    severity="High",
    ai_reasoning="Sample reasoning",
    evidence=[Evidence(type="log", reference="/path/to/log")]
)

# 3️⃣ Create full audit trace
audit_trace = AuditTrace(
    metadata=metadata,
    overall_risk_score=90,
    overall_risk_level="High",
    findings=[finding],
    dashboard_metrics={"total_findings": 1},
    compliance_score=95,
    control_status={"ISO27001_A.5.1.1": "Fail"}
)

# 4️⃣ Print JSON to check everything (Pydantic v2 compatible)
print(audit_trace.model_dump_json(indent=4))
