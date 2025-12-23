from typing import Dict, List
from backend.severity_config import RULE_WEIGHTS, BUSINESS_RISK_LEVELS


class RiskAggregator:
    """
    Aggregates risk across multiple findings and audits
    """

    def __init__(self):
        self.max_possible_score = sum(RULE_WEIGHTS.values())

    # ===============================
    # AGGREGATE RULE-LEVEL FINDINGS
    # ===============================
    def aggregate_findings(self, findings: List[Dict]) -> Dict:
        """
        findings example:
        [
            {"rule": "toxicity", "count": 3},
            {"rule": "policy_violation", "count": 2}
        ]
        """

        risk_breakdown = {}
        total_risk_score = 0

        for finding in findings:
            rule = finding.get("rule")
            count = finding.get("count", 1)

            weight = RULE_WEIGHTS.get(rule, 0)
            rule_risk = weight * count

            risk_breakdown[rule] = rule_risk
            total_risk_score += rule_risk

        # Normalize to 0–100
        normalized_score = min(
            round((total_risk_score / self.max_possible_score) * 100),
            100
        )

        business_risk = self._map_business_risk(normalized_score)

        return {
            "overall_risk_score": normalized_score,
            "overall_risk_level": business_risk["business_risk_level"],
            "risk_breakdown": risk_breakdown,
            "requires_immediate_action": (
                business_risk["business_risk_level"] in ["High", "Critical"]
            )
        }

    # ===============================
    # BUSINESS RISK MAPPING
    # ===============================
    def _map_business_risk(self, score: int) -> Dict:
        for level, data in BUSINESS_RISK_LEVELS.items():
            if data["min"] <= score <= data["max"]:
                return {
                    "business_risk_level": level,
                    "description": data["description"]
                }

        return {
            "business_risk_level": "Low",
            "description": "Minimal business impact"
        }
