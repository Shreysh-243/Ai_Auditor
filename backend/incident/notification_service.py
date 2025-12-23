class NotificationService:
    """
    Sends alerts when incidents occur.
    Currently logs notifications (extensible).
    """

    def notify(self, incident: dict):
        severity = incident["severity"]

        message = (
            f"\n🚨 INCIDENT ALERT 🚨\n"
            f"ID: {incident['incident_id']}\n"
            f"Severity: {severity}\n"
            f"Audit ID: {incident['audit_id']}\n"
            f"Risk Score: {incident['risk_score']}\n"
            f"Trend: {incident['trend']}\n"
            f"Action: {', '.join(incident['recommended_actions'])}\n"
        )

        # For now, console log
        print(message)

        # Later upgrades:
        # - Email
        # - Slack
        # - Jira
        # - ServiceNow
