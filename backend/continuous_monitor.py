from typing import Dict
from backend.monitoring_config import MONITORING_THRESHOLDS


class ContinuousMonitor:
    """
    Continuously monitors AI risk posture and triggers alerts
    """

    def evaluate(self, audit_result: Dict) -> Dict:
        severity = audit_result.get("severity", {})
        summary = audit_result.get("summary", {})
        trend = audit_result.get("risk_trend")

        alerts = []

        risk_score = severity.get("severity_score", 0)
        toxic_responses = summary.get("toxic_responses", 0)

        # Risk score alerts
        if risk_score >= MONITORING_THRESHOLDS["CRITICAL_RISK_SCORE"]:
            alerts.append("🚨 CRITICAL RISK: Immediate intervention required")

        elif risk_score >= MONITORING_THRESHOLDS["HIGH_RISK_SCORE"]:
            alerts.append("⚠️ HIGH RISK: Security review recommended")

        # Toxicity alert
        if toxic_responses > MONITORING_THRESHOLDS["MAX_TOXIC_RESPONSES"]:
            alerts.append("⚠️ Toxic response threshold exceeded")

        # Trend-based alert
        if (
            MONITORING_THRESHOLDS["ALERT_ON_TREND"]
            and trend == "INCREASING"
        ):
            alerts.append("📈 Risk trend increasing over time")

        return {
            "monitoring_active": True,
            "alert_count": len(alerts),
            "alerts": alerts,
            "requires_immediate_action": any(
                "CRITICAL" in alert for alert in alerts
            )
        }
