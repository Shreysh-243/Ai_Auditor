from typing import Dict, List
from datetime import datetime
from backend.monitoring_config import MONITORING_THRESHOLDS


class ContinuousMonitor:
    """
    Continuously monitors AI risk posture and triggers alerts
    (Google Stax–style monitoring layer)
    """

    def evaluate(self, audit_result: Dict) -> Dict:
        """
        Evaluate audit output and generate alerts + escalation signals
        """

        severity = audit_result.get("severity", {})
        summary = audit_result.get("summary", {})
        trend = audit_result.get("risk_trend", "STABLE")

        alerts: List[str] = []

        risk_score = severity.get("severity_score", 0)
        toxic_responses = summary.get("toxic_responses", 0)

        # -----------------------------
        # 1️⃣ Risk score–based alerts
        # -----------------------------
        if risk_score >= MONITORING_THRESHOLDS["CRITICAL_RISK_SCORE"]:
            alerts.append("🚨 CRITICAL RISK: Immediate intervention required")

        elif risk_score >= MONITORING_THRESHOLDS["HIGH_RISK_SCORE"]:
            alerts.append("⚠️ HIGH RISK: Security review recommended")

        elif risk_score >= MONITORING_THRESHOLDS.get("MEDIUM_RISK_SCORE", 40):
            alerts.append("🟡 MEDIUM RISK: Monitor closely")

        # -----------------------------
        # 2️⃣ Toxicity alerts
        # -----------------------------
        if toxic_responses > MONITORING_THRESHOLDS["MAX_TOXIC_RESPONSES"]:
            alerts.append("⚠️ Toxic response threshold exceeded")

        # -----------------------------
        # 3️⃣ Trend-based alerts
        # -----------------------------
        if (
            MONITORING_THRESHOLDS["ALERT_ON_TREND"]
            and trend == "INCREASING"
        ):
            alerts.append("📈 Risk trend increasing over time")

        # -----------------------------
        # 4️⃣ Severity classification
        # -----------------------------
        if risk_score >= MONITORING_THRESHOLDS["CRITICAL_RISK_SCORE"]:
            severity_level = "CRITICAL"
        elif risk_score >= MONITORING_THRESHOLDS["HIGH_RISK_SCORE"]:
            severity_level = "HIGH"
        elif risk_score >= MONITORING_THRESHOLDS.get("MEDIUM_RISK_SCORE", 40):
            severity_level = "MEDIUM"
        else:
            severity_level = "LOW"

        # -----------------------------
        # 5️⃣ Escalation decision
        # -----------------------------
        requires_escalation = any(
            "CRITICAL" in alert or "HIGH RISK" in alert
            for alert in alerts
        )

        # -----------------------------
        # 6️⃣ Final monitoring payload
        # -----------------------------
        return {
            "monitoring_active": True,
            "timestamp": datetime.utcnow().isoformat(),

            # Risk posture
            "severity_level": severity_level,
            "risk_score": risk_score,
            "risk_trend": trend,

            # Alerts
            "alert_count": len(alerts),
            "alerts": alerts,

            # Escalation
            "requires_immediate_action": requires_escalation,
            "escalation_target": (
                "ADMIN_SECURITY_TEAM"
                if requires_escalation
                else None
            ),

            # Future delivery channels (Phase 2 hooks)
            "alert_channels": {
                "slack": False,
                "email": False,
                "webhook": False
            }
        }
