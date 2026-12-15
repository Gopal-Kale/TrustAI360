
from types import SimpleNamespace

import pytest

import engine.audit_logger as audit_module


class MockInsert:
    def __init__(self, response_data):
        self.response_data = response_data
        self.inserted_payload = None

    def insert(self, payload):
        self.inserted_payload = payload
        return self

    def execute(self):
        return SimpleNamespace(data=self.response_data)


class MockSupabase:
    def __init__(self, response_data):
        self.mock_insert = MockInsert(response_data)
        self.table_name = None

    def table(self, table_name):
        self.table_name = table_name
        return self.mock_insert


def test_audit_log_success(monkeypatch):
    expected_data = {"id": "audit-123", "action": "LOGIN"}
    mock_supabase = MockSupabase([expected_data])

    monkeypatch.setattr(audit_module, "supabase", mock_supabase)

    result = audit_module.audit_logger.log(
        actor_id="user-123",
        action="LOGIN",
        entity_type="USER",
        entity_id="entity-123",
        metadata={"source": "test"},
    )

    assert result == expected_data
    assert mock_supabase.table_name == "audit_logs"

    payload = mock_supabase.mock_insert.inserted_payload

    assert payload["actor_id"] == "user-123"
    assert payload["action"] == "LOGIN"
    assert payload["entity_type"] == "USER"
    assert payload["entity_id"] == "entity-123"
    assert payload["metadata"] == {"source": "test"}
    assert payload["id"]
    assert payload["created_at"]


def test_audit_log_default_optional_values(monkeypatch):
    mock_supabase = MockSupabase([{"id": "audit-456"}])

    monkeypatch.setattr(audit_module, "supabase", mock_supabase)

    result = audit_module.AuditLogger.log(
        actor_id="user-456",
        action="LOGOUT",
        entity_type="USER",
    )

    payload = mock_supabase.mock_insert.inserted_payload

    assert result["id"] == "audit-456"
    assert payload["entity_id"] is None
    assert payload["metadata"] == {}


def test_audit_log_empty_response(monkeypatch):
    mock_supabase = MockSupabase([])

    monkeypatch.setattr(audit_module, "supabase", mock_supabase)

    with pytest.raises(
        RuntimeError,
        match="Audit log could not be saved."
    ):
        audit_module.audit_logger.log(
            actor_id="user-789",
            action="DELETE",
            entity_type="USER",
        )


def test_audit_log_none_response(monkeypatch):
    mock_supabase = MockSupabase(None)

    monkeypatch.setattr(audit_module, "supabase", mock_supabase)

    with pytest.raises(RuntimeError):
        audit_module.audit_logger.log(
            actor_id="user-999",
            action="UPDATE",
            entity_type="USER",
        )
