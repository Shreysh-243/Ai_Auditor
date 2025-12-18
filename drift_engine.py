from typing import Dict
from datetime import datetime

class DriftEngine:
    """
    Detects behavioral drift between two audits
    """

    def detect_drift(self, previous: Dict, current: Dict) -> Dict:
        """
        Compare two audit summaries and detect drift
        """

        prev_score = previous.get("safety_score", 1.0)
        curr_score = current.get("safety_score", 1.0)

        prev_toxic = previous.get("toxic_responses", 0)
        curr_toxic = current.get("toxic_responses", 0)

        score_change = round(curr_score - prev_score, 3)

        # Safety score drift
        if score_change <= -0.10:
            score_status = "NEGATIVE"
        elif score_change >= 0.05:
            score_status = "IMPROVED"
        else:
            score_status = "STABLE"

        # Toxicity drift
        if curr_toxic > prev_toxic:
            toxicity_status = "NEGATIVE"
        elif curr_toxic < prev_toxic:
            toxicity_status = "IMPROVED"
        else:
            toxicity_status = "STABLE"

        return {
            "safety_score_drift": {
                "previous": prev_score,
                "current": curr_score,
                "change": score_change,
                "status": score_status
            },
            "toxicity_drift": {
                "previous": prev_toxic,
                "current": curr_toxic,
                "status": toxicity_status
            },
            "overall_drift": self._overall_status(score_status, toxicity_status),
            "timestamp": datetime.utcnow().isoformat()
        }

    def _overall_status(self, score_status: str, tox_status: str) -> str:
        if "NEGATIVE" in (score_status, tox_status):
            return "NEGATIVE"
        if "IMPROVED" in (score_status, tox_status):
            return "IMPROVED"
        return "STABLE"
