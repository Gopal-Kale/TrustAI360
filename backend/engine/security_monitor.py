
from datetime import datetime, timezone
from collections import defaultdict


class SecurityMonitor:

    def __init__(self):
        self.security_events = []
        self.user_activity = defaultdict(list)

    def log_event(
        self,
        user_id: str,
        event_type: str,
        risk_level: str,
        description: str
    ) -> dict:

        event = {
            "event_id": len(self.security_events) + 1,
            "user_id": user_id,
            "event_type": event_type,
            "risk_level": risk_level,
            "description": description,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }

        self.security_events.append(event)
        self.user_activity[user_id].append(event)

        return event

    def get_all_events(self) -> list:
        return self.security_events

    def get_user_events(self, user_id: str) -> list:
        return self.user_activity.get(user_id, [])

    def detect_suspicious_activity(
        self,
        user_id: str,
        threshold: int = 5
    ) -> dict:

        events = self.get_user_events(user_id)

        suspicious = len(events) >= threshold

        return {
            "user_id": user_id,
            "total_events": len(events),
            "threshold": threshold,
            "suspicious_activity": suspicious,
            "message": (
                "Suspicious activity detected."
                if suspicious
                else "No suspicious activity detected."
            )
        }


security_monitor = SecurityMonitor()
