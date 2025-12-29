# backend/monitoring_worker.py

import asyncio
from sqlalchemy.orm import Session
from datetime import datetime
from .continuous_monitor import ContinuousMonitor
from .models import AuditRecord
from .database import SessionLocal


class MonitoringWorker:
    """
    Background worker for real-time monitoring (Stax-style)
    """

    def __init__(self):
        self.monitor = ContinuousMonitor()

    async def run(self):
        while True:
            db: Session = SessionLocal()
            try:
                audits = (
                    db.query(AuditRecord)
                    .order_by(AuditRecord.timestamp.desc())
                    .limit(5)
                    .all()
                )

                for audit in audits:
                    monitoring_result = self.monitor.evaluate({
                        "severity": {
                            "severity_score": audit.severity_score
                        },
                        "summary": {
                            "toxic_responses": audit.toxic_responses
                        },
                        "risk_trend": "STABLE"
                    })

                    # Store monitoring info
                    audit.detailed_results["monitoring"] = monitoring_result
                    db.commit()

            except Exception as e:
                print("Monitoring error:", e)

            finally:
                db.close()

            # run every 60 seconds
            await asyncio.sleep(60)
