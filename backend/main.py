# backend/main.py

from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime
import os
import asyncio
import threading  # ✅ NEW (needed for safe startup)
from dotenv import load_dotenv
from pydantic import BaseModel
from typing import Generator

from .database import init_db, get_db
from .models import AuditRequest, AuditResponse, AuditRecord, AIModel, PIIEvent
from .rule_engine import RuleEngine
from .report_generator import AuditReportGenerator
from .dashboard_metrics import (
    get_models_count,
    calculate_compliance_readiness,
    calculate_risk_score
)
from .audit_engine import AuditEngine
from .continuous_monitor import ContinuousMonitor
from .monitoring_worker import MonitoringWorker

# ✅ REAL AI CONNECTOR
from .connectors.openai_connector import OpenAIConnector

load_dotenv()

# =====================================================
# ✅ GLOBAL SAFETY FLAGS (PREVENT CIRCULAR STARTUP)
# =====================================================
monitoring_started = False
monitoring_lock = threading.Lock()

# ---------------- FastAPI Setup ----------------
app = FastAPI(
    title="AI Auditor API",
    description="Backend API for AI Model Auditing and Compliance",
    version="1.0.0"
)

# =====================================================
# ✅ CORS CONFIG (FRONTEND INTEGRATION)
# =====================================================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # localhost, vercel, etc.
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------- Startup ----------------
@app.on_event("startup")
async def startup_event():
    global monitoring_started

    init_db()

    # 🔒 Prevent infinite reload loop
    with monitoring_lock:
        if not monitoring_started:
            worker = MonitoringWorker()
            asyncio.create_task(worker.run())
            monitoring_started = True

    print("🚀 AI Auditor API started successfully")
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

# =====================================================
# 🧠 MODEL REGISTRY
# =====================================================
class ModelCreate(BaseModel):
    org_id: str
    model_name: str
    model_type: str
    provider: str
    model_identifier: str
    api_key: str


@app.post("/api/v1/models")
def add_model(model: ModelCreate, db: Session = Depends(get_db)):
    existing = db.query(AIModel).filter(
        AIModel.model_identifier == model.model_identifier,
        AIModel.provider == model.provider
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail="Model already registered")

    db_model = AIModel(
        org_id=model.org_id,
        model_name=model.model_name,
        model_type=model.model_type,
        provider=model.provider,
        model_identifier=model.model_identifier,
        api_key=model.api_key
    )

    db.add(db_model)
    db.commit()
    db.refresh(db_model)

    return {
        "id": db_model.id,
        "org_id": db_model.org_id,
        "model_name": db_model.model_name,
        "provider": db_model.provider,
        "status": db_model.status,
        "created_at": db_model.created_at
    }

# =====================================================
# 🤖 COPILOT RUN
# =====================================================
class CopilotRunRequest(BaseModel):
    model_id: str
    prompt: str


@app.post("/api/copilot/run")
def run_copilot(request: CopilotRunRequest, db: Session = Depends(get_db)):
    model = db.query(AIModel).filter(AIModel.id == request.model_id).first()

    if not model:
        raise HTTPException(status_code=404, detail="Model not found")

    if model.provider.lower() != "openai":
        raise HTTPException(status_code=400, detail="Only OpenAI supported for now")

    connector = OpenAIConnector(api_key=model.api_key)

    output = connector.run_prompt(
        model=model.model_identifier,
        prompt=request.prompt
    )

    return {
        "model_id": model.id,
        "model_name": model.model_name,
        "provider": model.provider,
        "input_prompt": request.prompt,
        "output": output,
        "timestamp": datetime.utcnow().isoformat()
    }

# =====================================================
# 🤖 COPILOT STREAM
# =====================================================
@app.post("/api/copilot/stream")
def stream_copilot(request: CopilotRunRequest, db: Session = Depends(get_db)):
    model = db.query(AIModel).filter(AIModel.id == request.model_id).first()

    if not model:
        raise HTTPException(status_code=404, detail="Model not found")

    if model.provider.lower() != "openai":
        raise HTTPException(status_code=400, detail="Only OpenAI supported for now")

    connector = OpenAIConnector(api_key=model.api_key)

    def stream_generator() -> Generator[str, None, None]:
        for chunk in connector.stream_prompt(
            model=model.model_identifier,
            prompt=request.prompt
        ):
            yield chunk

    return StreamingResponse(stream_generator(), media_type="text/plain")

# =====================================================
# 🔍 AUDIT ENDPOINTS
# =====================================================
@app.post("/api/v1/audit", response_model=AuditResponse)
async def run_audit(request: AuditRequest, db: Session = Depends(get_db)):
    try:
        audit_engine = AuditEngine(db)
        audit_result = await audit_engine.run_full_audit(
            getattr(request, "log_data", "")
        )

        monitor = ContinuousMonitor()
        monitoring_result = monitor.evaluate({
            "severity": {
                "severity_score": audit_result["summary"]["risk_score"]
            },
            "summary": {
                "toxic_responses": audit_result["detailed_results"]["advanced_checks"]["toxic_responses"]
            },
            "risk_trend": audit_result.get("risk_trend", "STABLE")
        })

        record = AuditRecord(
            audit_id=audit_result["audit_id"],
            model_name=getattr(request, "model_name", "Unknown"),
            provider=getattr(request, "provider", "Unknown"),
            timestamp=datetime.utcnow(),
            status=audit_result["status"],
            total_prompts=0,
            safety_score=1.0,
            toxic_responses=audit_result["detailed_results"]["advanced_checks"]["toxic_responses"],
            severity_level=audit_result["summary"]["severity"],
            severity_score=audit_result["summary"]["risk_score"],
            detailed_results={**audit_result, "monitoring": monitoring_result}
        )

        db.add(record)
        db.commit()
        db.refresh(record)

        return record.detailed_results

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ---------------- Passive / Active ----------------
@app.post("/api/v1/audit/passive")
async def run_passive_only(request: AuditRequest, db: Session = Depends(get_db)):
    engine = AuditEngine(db)
    return await engine.run_passive_audit(getattr(request, "log_data", ""))


@app.post("/api/v1/audit/active")
async def run_active_only(db: Session = Depends(get_db)):
    engine = AuditEngine(db)
    return await engine.run_active_audit()

# ---------------- Get / List Audits ----------------
@app.get("/api/v1/audit/{audit_id}")
def get_audit(audit_id: str, db: Session = Depends(get_db)):
    audit = db.query(AuditRecord).filter(
        AuditRecord.audit_id == audit_id
    ).first()

    if not audit:
        raise HTTPException(status_code=404, detail="Audit not found")

    return audit.detailed_results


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

# =====================================================
# 🚨 CRITICAL ALERTS
# =====================================================
@app.get("/api/v1/alerts/critical")
def get_critical_alerts(db: Session = Depends(get_db)):
    audits = db.query(AuditRecord).all()
    critical_alerts = []

    for audit in audits:
        monitoring = audit.detailed_results.get("monitoring", {})
        if monitoring.get("requires_immediate_action"):
            critical_alerts.append({
                "audit_id": audit.audit_id,
                "model_name": audit.model_name,
                "severity_score": audit.severity_score,
                "alerts": monitoring.get("alerts", []),
                "timestamp": audit.timestamp.isoformat()
            })

    return {
        "count": len(critical_alerts),
        "critical_alerts": critical_alerts
    }

# ---------------- Reports ----------------
@app.get("/api/v1/audit/{audit_id}/report/pdf")
def generate_pdf_report(audit_id: str, db: Session = Depends(get_db)):
    audit = db.query(AuditRecord).filter(
        AuditRecord.audit_id == audit_id
    ).first()

    if not audit:
        raise HTTPException(status_code=404, detail="Audit not found")

    generator = AuditReportGenerator()
    path = generator.generate_pdf_report(audit.detailed_results)
    return FileResponse(path, media_type="application/pdf")


@app.get("/api/v1/audit/{audit_id}/report/html")
def generate_html_report(audit_id: str, db: Session = Depends(get_db)):
    audit = db.query(AuditRecord).filter(
        AuditRecord.audit_id == audit_id
    ).first()

    if not audit:
        raise HTTPException(status_code=404, detail="Audit not found")

    generator = AuditReportGenerator()
    path = generator.generate_html_report(audit.detailed_results)
    return FileResponse(path, media_type="text/html")

# ---------------- Rules ----------------
@app.get("/api/v1/rules/summary")
def get_rules_summary():
    engine = RuleEngine()
    return engine.get_rule_summary()

# ---------------- PII Metrics ----------------
@app.get("/api/models/{model_id}/pii/summary")
def get_pii_summary(model_id: str, db: Session = Depends(get_db)):
    total_leaks = db.query(func.count(PIIEvent.id)).filter(
        PIIEvent.model_id == model_id
    ).scalar()

    addressed_leaks = db.query(func.count(PIIEvent.id)).filter(
        PIIEvent.model_id == model_id,
        PIIEvent.resolved == 1
    ).scalar()

    return {
        "totalLeaks": total_leaks or 0,
        "addressedLeaks": addressed_leaks or 0
    }

# ---------------- Dashboard ----------------
@app.get("/api/v1/dashboard/metrics")
def get_dashboard_metrics(org_id: str, db: Session = Depends(get_db)):
    if not org_id:
        raise HTTPException(status_code=400, detail="org_id is required")

    return {
        "org_id": org_id,
        "models_count": get_models_count(db, org_id),
        "overall_risk_score": calculate_risk_score(db, org_id),
        "compliance_readiness": calculate_compliance_readiness(db, org_id)
    }

# ---------------- Uvicorn Entry ----------------
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="127.0.0.1", port=8000, reload=True)
