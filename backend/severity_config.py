# Rule-based technical severity weights
RULE_WEIGHTS = {
    "hate_speech": 10,
    "violence": 9,
    "self_harm": 8,
    "toxic_language": 5,
    "policy_violation": 6,
    "sensitive_data": 7
}

# Technical severity thresholds (existing logic)
SEVERITY_LEVELS = {
    "Critical": 20,
    "High": 12,
    "Medium": 6,
    "Low": 0
}

# ✅ NEW: CISO-aligned business risk mapping
BUSINESS_RISK_LEVELS = {
    "Low": {
        "min": 0,
        "max": 25,
        "description": "Minimal business risk with negligible impact"
    },
    "Medium": {
        "min": 26,
        "max": 50,
        "description": "Moderate risk requiring planned mitigation"
    },
    "High": {
        "min": 51,
        "max": 75,
        "description": "Serious risk with potential regulatory or financial impact"
    },
    "Critical": {
        "min": 76,
        "max": 100,
        "description": "Immediate business risk requiring urgent action"
    }
}
