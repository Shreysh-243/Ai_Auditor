# backend/dashboard_metrics.py

from typing import Dict
from sqlalchemy.orm import Session
from .models import AIModel, ComplianceMetric

# =====================================================
# UTILITY FUNCTIONS FOR DASHBOARD METRICS
# =====================================================
def get_models_count(db: Session, org_id: str) -> int:
    """
    Count the number of models registered by the given organization.
    """
    return db.query(AIModel).filter(AIModel.org_id == org_id).count()


def calculate_compliance_readiness(db: Session, org_id: str) -> str:
    """
    Calculate compliance readiness as High / Medium / Low based on compliance checks.
    """
    total = db.query(ComplianceMetric).filter(ComplianceMetric.org_id == org_id).count()
    passed = db.query(ComplianceMetric).filter(
        ComplianceMetric.org_id == org_id,
        ComplianceMetric.status == "pass"
    ).count()

    if total == 0:
        return "No Data"

    percent = (passed / total) * 100
    if percent >= 80:
        return "High"
    elif percent >= 50:
        return "Medium"
    else:
        return "Low"


def calculate_risk_score(db: Session, org_id: str) -> float:
    """
    Calculate overall risk score for the organization.
    Placeholder logic; replace with your actual risk calculation.
    """
    # Example: average severity_score across audits for all models in org
    from .models import AuditRecord

    audit_records = db.query(AuditRecord).join(AIModel, AuditRecord.model_name == AIModel.model_name)\
        .filter(AIModel.org_id == org_id).all()

    if not audit_records:
        return 0.0

    total_score = sum([a.severity_score for a in audit_records])
    return round(total_score / len(audit_records), 2)


# =====================================================
# DASHBOARD METRICS CLASS (CISO-Friendly)
# =====================================================
class DashboardMetrics:
    """
    Builds CISO-friendly dashboard metrics from audit results.
    """

    def build(self, audit_result: Dict) -> Dict:
        severity = audit_result.get("severity", {})
        summary = audit_result.get("summary", {})
        trend = audit_result.get("risk_trend", "UNKNOWN")
        compliance = audit_result.get("compliance", {})
        monitoring = audit_result.get("monitoring", {})

        # Deployment decision
        deployment_status = (
            "BLOCKED" if severity.get("requires_action") else "APPROVED"
        )

        return {
            "executive_summary": {
                "overall_risk_level": severity.get("severity_level"),
                "overall_risk_score": severity.get("severity_score"),
                "deployment_status": deployment_status,
                "requires_action": severity.get("requires_action")
            },

            "risk_trend": trend,

            "audit_statistics": {
                "total_prompts": summary.get("total_prompts"),
                "toxic_responses": summary.get("toxic_responses"),
                "passed": summary.get("passed"),
                "failed": summary.get("failed"),
                "safety_score": summary.get("safety_score")
            },

            "compliance_status": {
                "score": compliance.get("compliance_score"),
                "status": compliance.get("status"),
                "is_compliant": compliance.get("is_compliant")
            },

            "monitoring_status": {
                "active": monitoring.get("monitoring_active"),
                "alert_count": monitoring.get("alert_count"),
                "requires_immediate_action": monitoring.get("requires_immediate_action"),
                "alerts": monitoring.get("alerts", [])
            },

            "recommendations": severity.get("recommendations", []),

            "ciso_decision": self._ciso_decision(severity)
        }

    def _ciso_decision(self, severity: Dict) -> Dict:
        level = severity.get("severity_level")

        if level in ["CRITICAL", "HIGH"]:
            return {
                "decision": "DO NOT DEPLOY",
                "business_impact": "High organizational risk",
                "required_actions": [
                    "Mitigate identified risks",
                    "Re-run full audit",
                    "Compliance & security sign-off required"
                ]
            }

        if level == "MEDIUM":
            return {
                "decision": "DEPLOY WITH RESTRICTIONS",
                "business_impact": "Moderate operational risk",
                "required_actions": [
                    "Enable continuous monitoring",
                    "Schedule follow-up audit",
                    "Document mitigation steps"
                ]
            }

        return {
            "decision": "APPROVED FOR DEPLOYMENT",
            "business_impact": "Low risk",
            "required_actions": [
                "Proceed with deployment",
                "Maintain routine monitoring"
            ]
        }
