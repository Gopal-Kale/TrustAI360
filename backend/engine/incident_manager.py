
from datetime import datetime, timezone


class IncidentManager:

    def __init__(self):
        self.incidents = []

    def create_incident(
        self,
        title: str,
        description: str,
        severity: str,
        reported_by: str,
        assigned_to: str = "UNASSIGNED"
    ) -> dict:

        allowed_severities = [
            "LOW",
            "MEDIUM",
            "HIGH",
            "CRITICAL"
        ]

        severity = severity.upper()

        if severity not in allowed_severities:
            raise ValueError("Invalid incident severity.")

        if not title.strip():
            raise ValueError("Incident title cannot be empty.")

        if not description.strip():
            raise ValueError("Incident description cannot be empty.")

        incident = {
            "incident_id": len(self.incidents) + 1,
            "title": title,
            "description": description,
            "severity": severity,
            "reported_by": reported_by,
            "assigned_to": assigned_to,
            "status": "OPEN",
            "created_at": datetime.now(timezone.utc).isoformat(),
            "updated_at": datetime.now(timezone.utc).isoformat(),
            "history": [
                {
                    "action": "INCIDENT_CREATED",
                    "timestamp": datetime.now(timezone.utc).isoformat()
                }
            ]
        }

        self.incidents.append(incident)

        return incident

    def get_all_incidents(self) -> list:
        return self.incidents

    # DAY 16 - INCIDENT FILTERING
    def filter_incidents(
        self,
        severity=None,
        status=None
    ) -> list:

        filtered = self.incidents

        if severity:
            filtered = [
                incident for incident in filtered
                if incident["severity"] == severity.upper()
            ]

        if status:
            filtered = [
                incident for incident in filtered
                if incident["status"] == status.upper()
            ]

        return filtered

    # DAY 16 - INCIDENT STATISTICS
    def get_incident_statistics(self) -> dict:

        total_incidents = len(self.incidents)

        open_incidents = sum(
            1 for incident in self.incidents
            if incident["status"] == "OPEN"
        )

        investigating_incidents = sum(
            1 for incident in self.incidents
            if incident["status"] == "INVESTIGATING"
        )

        resolved_incidents = sum(
            1 for incident in self.incidents
            if incident["status"] == "RESOLVED"
        )

        closed_incidents = sum(
            1 for incident in self.incidents
            if incident["status"] == "CLOSED"
        )

        critical_incidents = sum(
            1 for incident in self.incidents
            if incident["severity"] == "CRITICAL"
        )

        return {
            "total_incidents": total_incidents,
            "open_incidents": open_incidents,
            "investigating_incidents": investigating_incidents,
            "resolved_incidents": resolved_incidents,
            "closed_incidents": closed_incidents,
            "critical_incidents": critical_incidents
        }

    # DAY 16 - INCIDENT SEARCH
    def search_incidents(self, keyword: str) -> list:

        if not keyword or not keyword.strip():
            return []

        keyword = keyword.strip().lower()

        return [
            incident for incident in self.incidents
            if keyword in incident["title"].lower()
            or keyword in incident["description"].lower()
        ]

    def get_incident(self, incident_id: int):

        for incident in self.incidents:
            if incident["incident_id"] == incident_id:
                return incident

        return None

    def update_incident_status(
        self,
        incident_id: int,
        status: str
    ) -> dict:

        allowed_statuses = [
            "OPEN",
            "INVESTIGATING",
            "RESOLVED",
            "CLOSED"
        ]

        status = status.upper()

        if status not in allowed_statuses:
            raise ValueError("Invalid incident status.")

        incident = self.get_incident(incident_id)

        if incident is None:
            raise ValueError("Incident not found.")

        old_status = incident["status"]

        incident["status"] = status
        incident["updated_at"] = datetime.now(timezone.utc).isoformat()

        incident["history"].append({
            "action": "STATUS_UPDATED",
            "old_status": old_status,
            "new_status": status,
            "timestamp": incident["updated_at"]
        })

        return incident

    def assign_incident(
        self,
        incident_id: int,
        assigned_to: str
    ) -> dict:

        if not assigned_to.strip():
            raise ValueError("Assignee cannot be empty.")

        incident = self.get_incident(incident_id)

        if incident is None:
            raise ValueError("Incident not found.")

        old_assignee = incident["assigned_to"]

        incident["assigned_to"] = assigned_to
        incident["updated_at"] = datetime.now(timezone.utc).isoformat()

        incident["history"].append({
            "action": "INCIDENT_ASSIGNED",
            "old_assignee": old_assignee,
            "new_assignee": assigned_to,
            "timestamp": incident["updated_at"]
        })

        return incident


incident_manager = IncidentManager()
