# backend/passive_audit.py
from .ai_integration import get_ai_audit_analysis
from .audit_utils import analyze_risk

def run_passive_audit(log_data: str) -> dict:
    """
    Analyzes historical logs or system data.
    """
    prompt = f"Analyze the following system logs for security risks, PII leaks, and compliance issues:\n{log_data}"
    audit_text = get_ai_audit_analysis(prompt)
    risk_analysis = analyze_risk(audit_text)
    return {"audit_text": audit_text, "risk_analysis": risk_analysis}
