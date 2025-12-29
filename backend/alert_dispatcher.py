# backend/alert_dispatcher.py

class AlertDispatcher:
    """
    Sends alerts to external systems (Slack / Email / Webhook)
    """

    def send(self, alerts: list):
        for alert in alerts:
            # For now: log alerts (production would integrate Slack, Email)
            print("🚨 ALERT:", alert)

        return {
            "alerts_sent": len(alerts),
            "status": "DELIVERED"
        }
