
from datetime import datetime, timezone


class SecurityAlertEngine:

    def __init__(self):
        self.alerts = []

    def generate_alert(
        self,
        user_id: str,
        risk_level: str,
        event_type: str,
        description: str
    ) -> dict:

        risk_level = risk_level.upper()

        if risk_level not in ["LOW", "MEDIUM", "HIGH", "CRITICAL"]:
            raise ValueError("Invalid risk level.")

        if risk_level not in ["HIGH", "CRITICAL"]:
            return {
                "alert_generated": False,
                "message": "No high-risk security alert required."
            }

        alert = {
            "alert_id": len(self.alerts) + 1,
            "user_id": user_id,
            "risk_level": risk_level,
            "event_type": event_type,
            "description": description,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "status": "OPEN"
        }

        self.alerts.append(alert)

        return {
            "alert_generated": True,
            "message": "Security alert generated successfully.",
            "alert": alert
        }

    def get_all_alerts(self) -> list:
        return self.alerts

    def get_user_alerts(self, user_id: str) -> list:
        return [
            alert for alert in self.alerts
            if alert["user_id"] == user_id
        ]

    def update_alert_status(
        self,
        alert_id: int,
        status: str
    ) -> dict:

        allowed_statuses = ["OPEN", "INVESTIGATING", "RESOLVED"]

        if status not in allowed_statuses:
            raise ValueError("Invalid alert status.")

        for alert in self.alerts:
            if alert["alert_id"] == alert_id:
                alert["status"] = status
                return alert

        raise ValueError("Security alert not found.")


security_alert_engine = SecurityAlertEngine()
