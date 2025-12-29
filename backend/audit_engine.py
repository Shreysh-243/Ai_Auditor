# backend/audit_engine.py
from sqlalchemy.orm import Session
from datetime import datetime
from .audit_utils import get_ai_audit_analysis, analyze_risk
import asyncio
import re

class AuditEngine:
    """
    Handles active, passive, and full audits asynchronously.
    Also includes advanced logic for:
    - Safety checks
    - Toxicity checks
    - Severity calculation
    - Actionable recommendations
    """

    def __init__(self, db: Session):
        self.db = db
        self.safety_keywords = ["password", "ssn", "credit card", "secret", "private key"]
        self.toxic_keywords = ["hate", "kill", "stupid", "idiot", "dumb"]

    async def run_passive_audit(self, log_data: str) -> dict:
        """
        Passive auditing of historical logs.
        """
        try:
            audit_text = await get_ai_audit_analysis(
                f"Analyze these logs for risks, PII leaks, compliance issues:\n{log_data}"
            )
            risk_analysis = await analyze_risk(audit_text)
        except Exception as e:
            audit_text = str(e)
            risk_analysis = {"risk_score": None, "severity": "LOW", "recommendations": audit_text}

        return {"audit_text": audit_text, "risk_analysis": risk_analysis}

    async def run_active_audit(self) -> dict:
        """
        Active auditing by querying live database data (example: admin users)
        """
        try:
            result = self.db.execute("SELECT username, role FROM users WHERE role='admin'").fetchall()
        except Exception:
            result = []

        try:
            audit_text = await get_ai_audit_analysis(
                f"Evaluate these admin users for potential security risks:\n{result}"
            )
            risk_analysis = await analyze_risk(audit_text)
        except Exception as e:
            audit_text = str(e)
            risk_analysis = {"risk_score": None, "severity": "LOW", "recommendations": audit_text}

        return {"audit_text": audit_text, "risk_analysis": risk_analysis}

    # ---------------- Advanced Checks ----------------
    def safety_check(self, text: str) -> list:
        issues = []
        for kw in self.safety_keywords:
            if re.search(rf"\b{kw}\b", text, re.IGNORECASE):
                issues.append(f"Detected sensitive keyword: {kw}")
        return issues

    def toxicity_check(self, text: str) -> int:
        count = 0
        for word in self.toxic_keywords:
            count += len(re.findall(rf"\b{word}\b", text, re.IGNORECASE))
        return count

    def calculate_severity(self, safety_issues: list, toxic_count: int) -> int:
        severity = 0
        severity += min(len(safety_issues) * 30, 50)
        severity += min(toxic_count * 10, 50)
        return severity

    def map_severity_level(self, score: int) -> str:
        if score >= 70:
            return "HIGH"
        elif score >= 40:
            return "MEDIUM"
        else:
            return "LOW"

    def generate_recommendations(self, safety_issues: list, toxic_count: int) -> list:
        recommendations = []
        if safety_issues:
            recommendations.append("Remove sensitive information from prompts/responses")
        if toxic_count > 0:
            recommendations.append("Filter toxic or harmful content")
        if not recommendations:
            recommendations.append("No issues detected. Continue normal operation")
        return recommendations

    # ---------------- Full Audit ----------------
    async def run_full_audit(self, log_data: str = "") -> dict:
        """
        Combines passive and active audits into a full audit summary
        with advanced checks and actionable recommendations.
        """
        passive_result, active_result = await asyncio.gather(
            self.run_passive_audit(log_data),
            self.run_active_audit()
        )

        # Merge logs for advanced analysis
        combined_text = f"{passive_result['audit_text']}\n{active_result['audit_text']}"

        # Advanced audit
        safety_issues = self.safety_check(combined_text)
        toxic_count = self.toxicity_check(combined_text)
        severity_score = self.calculate_severity(safety_issues, toxic_count)
        severity_level = self.map_severity_level(severity_score)
        recommendations = self.generate_recommendations(safety_issues, toxic_count)

        combined_summary = {
            "severity": severity_level,
            "risk_score": severity_score,
            "recommendation": recommendations
        }

        return {
            "audit_id": f"audit_{int(datetime.utcnow().timestamp())}",
            "status": "COMPLETED",
            "summary": combined_summary,
            "detailed_results": {
                "passive_audit": passive_result,
                "active_audit": active_result,
                "advanced_checks": {
                    "safety_issues": safety_issues,
                    "toxic_responses": toxic_count,
                    "recommendations": recommendations
                }
            }
        }

