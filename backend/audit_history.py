import json
import os
from datetime import datetime
from typing import Dict, List


class AuditHistory:
    """
    Stores audit history and analyzes risk trends
    """

    FILE_PATH = "backend/audit_history.json"

    def __init__(self):
        if not os.path.exists(self.FILE_PATH):
            with open(self.FILE_PATH, "w") as f:
                json.dump([], f)

    # ===============================
    # SAVE AUDIT RESULT
    # ===============================
    def save_audit(self, audit_result: Dict):
        history = self._load_history()

        history.append({
            "timestamp": datetime.utcnow().isoformat(),
            "risk_score": audit_result.get("overall_risk_score"),
            "risk_level": audit_result.get("overall_risk_level")
        })

        self._save_history(history)

    # ===============================
    # TREND ANALYSIS
    # ===============================
    def analyze_trend(self) -> Dict:
        history = self._load_history()

        if len(history) < 2:
            return {
                "risk_trend": "Insufficient data",
                "message": "At least two audits required for trend analysis"
            }

        latest = history[-1]
        previous = history[-2]

        current_score = latest["risk_score"]
        previous_score = previous["risk_score"]

        trend = "Stable"
        if current_score > previous_score:
            trend = "Increasing"
        elif current_score < previous_score:
            trend = "Decreasing"

        percentage_change = round(
            ((current_score - previous_score) / previous_score) * 100, 2
        )

        return {
            "current_risk_score": current_score,
            "previous_risk_score": previous_score,
            "risk_trend": trend,
            "trend_percentage": percentage_change,
            "last_audit": latest["timestamp"]
        }

    # ===============================
    # INTERNAL HELPERS
    # ===============================
    def _load_history(self) -> List[Dict]:
        with open(self.FILE_PATH, "r") as f:
            return json.load(f)

    def _save_history(self, history: List[Dict]):
        with open(self.FILE_PATH, "w") as f:
            json.dump(history, f, indent=2)
