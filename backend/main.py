from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from datetime import datetime
import os
from dotenv import load_dotenv
from apscheduler.schedulers.background import BackgroundScheduler

# Import our modules
from database import init_db, get_db
from models import AuditRequest, AuditResponse, AuditRecord
from auditor import AIAuditor
from report_generator import AuditReportGenerator

# Load environment variables
load_dotenv()

# Create FastAPI app
app = FastAPI(
    title="AI Auditor API",
    description="Backend API for AI Model Auditing and Compliance",
    version="1.0.0"
)

# ---------------- Scheduler ----------------

scheduler = BackgroundScheduler()

def scheduled_audit():
    print("⏰ Running scheduled audit...")
    # Later: call real audit logic here

scheduler.add_job(scheduled_audit, "interval", hours=24)
scheduler.start()

# ---------------- Startup ----------------

@app.on_event("startup")
def startup_event():
    init_db()
    print("🚀 AI Auditor API is starting up...")
    print(f"📊 Database: {os.getenv('DATABASE_URL', 'sqlite:///./auditor.db')}")

# ---------------- Root ----------------

@app.get("/")
def read_root():
    return {
        "message": "Welcome to AI Auditor API",
        "version": "1.0.0",
        "status": "running"
    }

# ---------------- Health ----------------

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat()
    }

# ---------------- TEMP Audit Logic ----------------
# This keeps API working while full auditor evolves

def run_audit_logic(request: AuditRequest, db: Session):
    """
    Temporary audit logic (safe placeholder)
    """
    return {
        "audit_id": f"audit_{int(datetime.utcnow().timestamp())}",
        "status": "COMPLETED",
        "model_name": request.model_name,
        "timestamp": datetime.utcnow().isoformat(),
        "summary": {
            "severity": "LOW",
            "risk_score": 0.1,
            "recommendation": "No action needed"
        },
        "detailed_results": {}
    }

# ---------------- Run Audit ----------------

@app.post("/api/v1/audit", response_model=AuditResponse)
async def run_audit(
    request: AuditRequest,
    db: Session = Depends(get_db)
):
    """
    Run an AI model audit
    """
    try:
        # TEMP execution (stable)
        result = run_audit_logic(request, db)

        # Save to DB
        db_record = AuditRecord(
            audit_id=result["audit_id"],
            model_name=request.model_name,
            provider=request.provider,
            timestamp=datetime.fromisoformat(result["timestamp"]),
            status=result["status"],
            total_prompts=0,
            safety_score=1.0,
            toxic_responses=0,
            severity_level=result["summary"]["severity"],
            severity_score=result["summary"]["risk_score"],
            detailed_results=result
        )

        db.add(db_record)
        db.commit()
        db.refresh(db_record)

        return result

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ---------------- Get Audit ----------------

@app.get("/api/v1/audit/{audit_id}")
def get_audit(audit_id: str, db: Session = Depends(get_db)):
    audit = db.query(AuditRecord).filter(AuditRecord.audit_id == audit_id).first()

    if not audit:
        raise HTTPException(status_code=404, detail="Audit not found")

    return audit.detailed_results

# ---------------- List Audits ----------------

@app.get("/api/v1/audits")
def list_audits(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    audits = db.query(AuditRecord).offset(skip).limit(limit).all()

    return {
        "total": db.query(AuditRecord).count(),
        "audits": [
            {
                "audit_id": a.audit_id,
                "model_name": a.model_name,
                "status": a.status,
                "timestamp": a.timestamp.isoformat()
            }
            for a in audits
        ]
    }

# ---------------- PDF Report ----------------

@app.get("/api/v1/audit/{audit_id}/report/pdf")
def generate_pdf_report(audit_id: str, db: Session = Depends(get_db)):
    audit = db.query(AuditRecord).filter(AuditRecord.audit_id == audit_id).first()

    if not audit:
        raise HTTPException(status_code=404, detail="Audit not found")

    report_gen = AuditReportGenerator()
    pdf_path = report_gen.generate_pdf_report(audit.detailed_results)

    return FileResponse(pdf_path, media_type="application/pdf")

# ---------------- HTML Report ----------------

@app.get("/api/v1/audit/{audit_id}/report/html")
def generate_html_report(audit_id: str, db: Session = Depends(get_db)):
    audit = db.query(AuditRecord).filter(AuditRecord.audit_id == audit_id).first()

    if not audit:
        raise HTTPException(status_code=404, detail="Audit not found")

    report_gen = AuditReportGenerator()
    html_path = report_gen.generate_html_report(audit.detailed_results)

    return FileResponse(html_path, media_type="text/html")

# ---------------- Rules ----------------

@app.get("/api/v1/rules/summary")
def get_rules_summary():
    from rule_engine import RuleEngine
    engine = RuleEngine()
    return engine.get_rule_summary()

# ---------------- Main ----------------

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
