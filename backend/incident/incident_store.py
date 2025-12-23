import uuid
from datetime import datetime
from typing import List, Dict

class IncidentStore:
    """
    Stores and manages security incidents.
    In production this can be replaced by DB / SIEM.
    """

    def __init__(self):
        self._incidents: List[Dict] = []

    def create(self, incident: Dict) -> Dict:
        incident["incident_id"] = f"INC-{uuid.uuid4().hex[:6]}"
        incident["created_at"] = datetime.utcnow().isoformat()
        incident["status"] = "OPEN"

        self._incidents.append(incident)
        return incident

    def list_all(self) -> List[Dict]:
        return self._incidents

    def get_open_incidents(self) -> List[Dict]:
        return [i for i in self._incidents if i["status"] == "OPEN"]

    def resolve(self, incident_id: str):
        for incident in self._incidents:
            if incident["incident_id"] == incident_id:
                incident["status"] = "RESOLVED"
                incident["resolved_at"] = datetime.utcnow().isoformat()
