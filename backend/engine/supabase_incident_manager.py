
from datetime import datetime, timezone


class SupabaseIncidentManager:

    @staticmethod
    def _now():
        return datetime.now(timezone.utc).isoformat()

    @staticmethod
    def _format_incident(record: dict) -> dict:
        return {
            "incident_id": record["id"],
            "title": record["incident_type"],
            "description": record.get("description") or "",
            "severity": (record.get("severity") or "medium").upper(),
            "status": (record.get("status") or "reported").upper(),
            "reported_by": record["user_id"],
            "assigned_to": record.get("assigned_to") or "UNASSIGNED",
            "created_at": record.get("created_at"),
            "updated_at": record.get("updated_at"),
            "history": record.get("history") or []
        }

    def create_incident(
        self,
        client,
        user_id: str,
        organization_id,
        title: str,
        description: str,
        severity: str,
        assigned_to: str = "UNASSIGNED"
    ) -> dict:

        now = self._now()

        history = [{
            "action": "CREATED",
            "changed_by": user_id,
            "timestamp": now,
            "details": "Incident created."
        }]

        payload = {
            "user_id": user_id,
            "organization_id": organization_id,
            "incident_type": title.strip(),
            "description": description.strip(),
            "severity": severity.lower(),
            "assigned_to": assigned_to.strip(),
            "history": history,
            "created_at": now,
            "updated_at": now
        }

        response = (
            client.table("incidents")
            .insert(payload)
            .execute()
        )

        if not response.data:
            raise RuntimeError("Incident was not saved to Supabase.")

        return self._format_incident(response.data[0])

    def get_all_incidents(self, client) -> list:
        response = (
            client.table("incidents")
            .select("*")
            .order("created_at", desc=True)
            .execute()
        )

        return [
            self._format_incident(record)
            for record in (response.data or [])
        ]

    def get_incident(self, client, incident_id: str):
        response = (
            client.table("incidents")
            .select("*")
            .eq("id", incident_id)
            .limit(1)
            .execute()
        )

        if not response.data:
            return None

        return self._format_incident(response.data[0])

    def update_incident_status(
        self,
        client,
        user_id: str,
        incident_id: str,
        status: str
    ) -> dict:

        incident = self.get_incident(client, incident_id)

        if incident is None:
            raise ValueError("Incident not found.")

        now = self._now()
        history = incident["history"]

        history.append({
            "action": "STATUS_UPDATED",
            "changed_by": user_id,
            "timestamp": now,
            "old_status": incident["status"],
            "new_status": status.upper()
        })

        response = (
            client.table("incidents")
            .update({
                "status": status.lower(),
                "history": history,
                "updated_at": now
            })
            .eq("id", incident_id)
            .execute()
        )

        if not response.data:
            raise RuntimeError("Incident status update failed.")

        return self._format_incident(response.data[0])

    def assign_incident(
        self,
        client,
        user_id: str,
        incident_id: str,
        assigned_to: str
    ) -> dict:

        incident = self.get_incident(client, incident_id)

        if incident is None:
            raise ValueError("Incident not found.")

        now = self._now()
        history = incident["history"]

        history.append({
            "action": "ASSIGNED",
            "changed_by": user_id,
            "timestamp": now,
            "old_assignee": incident["assigned_to"],
            "new_assignee": assigned_to
        })

        response = (
            client.table("incidents")
            .update({
                "assigned_to": assigned_to.strip(),
                "history": history,
                "updated_at": now
            })
            .eq("id", incident_id)
            .execute()
        )

        if not response.data:
            raise RuntimeError("Incident assignment failed.")

        return self._format_incident(response.data[0])


supabase_incident_manager = SupabaseIncidentManager()
