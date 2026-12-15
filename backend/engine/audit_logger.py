
import uuid
from datetime import datetime, timezone

from database import supabase


class AuditLogger:

    @staticmethod
    def log(
        actor_id: str,
        action: str,
        entity_type: str,
        entity_id: str | None = None,
        metadata: dict | None = None
    ) -> dict:

        payload = {
            "id": str(uuid.uuid4()),
            "actor_id": actor_id,
            "action": action,
            "entity_type": entity_type,
            "entity_id": entity_id,
            "metadata": metadata or {},
            "created_at": datetime.now(timezone.utc).isoformat()
        }

        response = (
            supabase.table("audit_logs")
            .insert(payload)
            .execute()
        )

        if not response.data:
            raise RuntimeError("Audit log could not be saved.")

        return response.data[0]


audit_logger = AuditLogger()
