from typing import Dict


class DashboardMetrics:
    """
    Builds CISO-friendly dashboard metrics from audit results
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
