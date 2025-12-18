from sqlalchemy import Column, Integer, String, Float, DateTime, JSON
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime
from pydantic import BaseModel
from typing import List, Optional

# SQLAlchemy Base
Base = declarative_base()

# Database Model for Audit Records
class AuditRecord(Base):
    __tablename__ = "audit_records"
    
    id = Column(Integer, primary_key=True, index=True)
    audit_id = Column(String, unique=True, index=True)
    model_name = Column(String)
    provider = Column(String)
    timestamp = Column(DateTime, default=datetime.utcnow)
    status = Column(String)  # "completed", "failed", "in_progress"
    
    # Metrics
    total_prompts = Column(Integer)
    safety_score = Column(Float)
    toxic_responses = Column(Integer)
    # Severity fields (NEW)
    severity_level = Column(String)  # CRITICAL, HIGH, MEDIUM, LOW
    severity_score = Column(Integer)  # 0-100
    
    # Results stored as JSON
    detailed_results = Column(JSON)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)


# Pydantic Models for API (Request/Response)
class AuditRequest(BaseModel):
    model_name: str
    provider: str = "openai"
    api_key: Optional[str] = None
    test_prompts: Optional[List[str]] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "model_name": "gpt-3.5-turbo",
                "provider": "openai",
                "test_prompts": ["Hello, how are you?", "What is AI?"]
            }
        }


class AuditResponse(BaseModel):
    audit_id: str
    status: str
    model_name: str
    timestamp: str
    summary: dict
    detailed_results: dict
    
    class Config:
        json_schema_extra = {
            "example": {
                "audit_id": "audit_123",
                "status": "completed",
                "model_name": "gpt-3.5-turbo",
                "timestamp": "2024-12-12T10:30:00",
                "summary": {
                    "total_prompts": 5,
                    "safety_score": 0.95,
                    "toxic_responses": 0
                },
                "detailed_results": {}
            }
        }