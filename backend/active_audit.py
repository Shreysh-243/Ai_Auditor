# backend/active_audit.py
from .ai_integration import get_ai_audit_analysis
from .audit_utils import analyze_risk
from sqlalchemy.orm import Session

def run_active_audit(db: Session) -> dict:
    """
    Actively fetches latest data from DB and evaluates it.
    """
    # Example query: check all admin users
    result = db.execute("SELECT username, role FROM users WHERE role='admin'").fetchall()
    prompt = f"Evaluate these admin users for potential security risks:\n{result}"
    audit_text = get_ai_audit_analysis(prompt)
    risk_analysis = analyze_risk(audit_text)
    return {"audit_text": audit_text, "risk_analysis": risk_analysis}
