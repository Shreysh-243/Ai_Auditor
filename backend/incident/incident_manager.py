from backend.incident.incident_store import IncidentStore
from backend.incident.notification_service import NotificationService

class IncidentManager:
    """
    Creates and escalates incidents based on monitoring results.
    """

    def __init__(self):
        self.store = IncidentStore()
        self.notifier = NotificationService()

    def create_incident(self, audit_result: dict, monitoring_result: dict) -> dict:
        severity = audit_result["severity"]["severity_level"]

        incident = {
            "audit_id": audit_result["audit_id"],
            "severity": severity,
            "risk_score": audit_result["severity"]["severity_score"],
            "trend": monitoring_result.get("trend"),
            "recommended_actions": audit_result["severity"]["recommendations"]
        }

        saved_incident = self.store.create(incident)

        # Notify SOC / CISO
        self.notifier.notify(saved_incident)

        return saved_incident

    def get_summary(self) -> dict:
        incidents = self.store.list_all()
        open_incidents = self.store.get_open_incidents()

        return {
            "total_incidents": len(incidents),
            "open_incidents": len(open_incidents),
            "latest_incident": incidents[-1] if incidents else None
        }
