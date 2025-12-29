# backend/models.py

from sqlalchemy import Column, Integer, String, Float, DateTime, JSON
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime
from pydantic import BaseModel
from typing import List, Optional
import uuid
from sqlalchemy.sql import func

# SQLAlchemy Base
Base = declarative_base()

# =====================================================
# AI MODEL REGISTRY (Models added by organization)
# =====================================================
class AIModel(Base):
    __tablename__ = "models"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    org_id = Column(String, nullable=False)                 # Added org_id for scoping
    model_name = Column(String, nullable=False)
    model_type = Column(String, nullable=False)            # LLM, Vision
    provider = Column(String, nullable=False)              # OpenAI, Anthropic
    model_identifier = Column(String, nullable=False)      # gpt-4.1
    api_key = Column(String, nullable=False)               # env ref / encrypted
    audit_mode = Column(String, default="explicit")
    data_retention = Column(String, default="summary_only")
    status = Column(String, default="active")
    created_at = Column(DateTime, server_default=func.now())


# =====================================================
# AUDIT RECORDS
# =====================================================
class AuditRecord(Base):
    __tablename__ = "audit_records"

    id = Column(Integer, primary_key=True, index=True)
    audit_id = Column(String, unique=True, index=True)
    model_id = Column(String)
    model_name = Column(String)
    provider = Column(String)
    timestamp = Column(DateTime, default=datetime.utcnow)
    status = Column(String)

    total_prompts = Column(Integer)
    safety_score = Column(Float)
    toxic_responses = Column(Integer)

    severity_level = Column(String)
    severity_score = Column(Float)

    detailed_results = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)


# =====================================================
# API SCHEMAS
# =====================================================
class AuditRequest(BaseModel):
    model_id: str
    test_prompts: Optional[List[str]] = None


class AuditResponse(BaseModel):
    audit_id: str
    status: str
    model_name: str
    timestamp: str
    summary: dict
    detailed_results: dict

# =====================================================
# PII EVENTS (for PII Metrics Dashboard)
# =====================================================
class PIIEvent(Base):
    __tablename__ = "pii_events"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    org_id = Column(String, nullable=True)
    model_id = Column(String, nullable=False)
    category = Column(String)          # contact, financial, identity, health
    severity = Column(String)          # LOW / MEDIUM / HIGH
    source = Column(String)            # user-provided / model-generated
    resolved = Column(Integer, default=0)
    timestamp = Column(DateTime, default=datetime.utcnow)


# =====================================================
# COMPLIANCE METRICS (for compliance readiness)
# =====================================================
class ComplianceMetric(Base):
    __tablename__ = "compliance_metrics"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    org_id = Column(String, nullable=False)
    check_name = Column(String, nullable=False)   # e.g., "Data Privacy Check"
    status = Column(String, nullable=False)       # "pass" or "fail"
    details = Column(JSON, nullable=True)         # optional extra info
    timestamp = Column(DateTime, default=datetime.utcnow)
