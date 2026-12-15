
from types import SimpleNamespace

import pytest

from engine.supabase_incident_manager import (
    SupabaseIncidentManager,
    supabase_incident_manager,
)


class MockQuery:
    def __init__(self, response_data):
        self.response_data = response_data
        self.payload = None
        self.filters = []
        self.operation = None

    def insert(self, payload):
        self.operation = "insert"
        self.payload = payload
        return self

    def select(self, *args, **kwargs):
        self.operation = "select"
        return self

    def update(self, payload):
        self.operation = "update"
        self.payload = payload
        return self

    def eq(self, column, value):
        self.filters.append((column, value))
        return self

    def limit(self, value):
        return self

    def order(self, column, desc=False):
        return self

    def execute(self):
        return SimpleNamespace(data=self.response_data)


class MockClient:
    def __init__(self, responses):
        self.responses = list(responses)
        self.queries = []

    def table(self, table_name):
        assert table_name == "incidents"

        response_data = (
            self.responses.pop(0)
            if self.responses
            else []
        )

        query = MockQuery(response_data)
        self.queries.append(query)
        return query


def sample_record(**overrides):
    record = {
        "id": "incident-123",
        "incident_type": "Security Breach",
        "description": "Suspicious activity detected",
        "severity": "high",
        "status": "reported",
        "user_id": "user-123",
        "assigned_to": "admin-123",
        "created_at": "2026-12-11T09:00:00+00:00",
        "updated_at": "2026-12-11T09:00:00+00:00",
        "history": [],
    }

    record.update(overrides)
    return record


def test_format_incident_with_default_values():
    record = {
        "id": "incident-456",
        "incident_type": "Test Incident",
        "user_id": "user-456",
        "severity": None,
        "status": None,
        "assigned_to": None,
        "description": None,
        "history": None,
    }

    result = SupabaseIncidentManager._format_incident(record)

    assert result["incident_id"] == "incident-456"
    assert result["title"] == "Test Incident"
    assert result["description"] == ""
    assert result["severity"] == "MEDIUM"
    assert result["status"] == "REPORTED"
    assert result["reported_by"] == "user-456"
    assert result["assigned_to"] == "UNASSIGNED"
    assert result["history"] == []


def test_create_incident_success():
    client = MockClient([[sample_record()]])

    result = supabase_incident_manager.create_incident(
        client=client,
        user_id="user-123",
        organization_id="org-123",
        title="  Security Breach  ",
        description="  Suspicious activity  ",
        severity="HIGH",
        assigned_to="  admin-123  ",
    )

    assert result["incident_id"] == "incident-123"
    assert result["severity"] == "HIGH"

    payload = client.queries[0].payload

    assert payload["incident_type"] == "Security Breach"
    assert payload["description"] == "Suspicious activity"
    assert payload["severity"] == "high"
    assert payload["assigned_to"] == "admin-123"
    assert payload["organization_id"] == "org-123"
    assert payload["history"][0]["action"] == "CREATED"


def test_create_incident_failure():
    client = MockClient([[]])

    with pytest.raises(
        RuntimeError,
        match="Incident was not saved to Supabase."
    ):
        supabase_incident_manager.create_incident(
            client,
            "user-123",
            "org-123",
            "Test",
            "Description",
            "high",
        )


def test_get_all_incidents_success():
    client = MockClient([
        [
            sample_record(),
            sample_record(id="incident-456"),
        ]
    ])

    result = supabase_incident_manager.get_all_incidents(client)

    assert len(result) == 2
    assert result[0]["incident_id"] == "incident-123"
    assert result[1]["incident_id"] == "incident-456"


def test_get_all_incidents_empty():
    client = MockClient([None])

    result = supabase_incident_manager.get_all_incidents(client)

    assert result == []


def test_get_incident_success():
    client = MockClient([[sample_record()]])

    result = supabase_incident_manager.get_incident(
        client,
        "incident-123",
    )

    assert result["incident_id"] == "incident-123"
    assert client.queries[0].filters == [("id", "incident-123")]


def test_get_incident_not_found():
    client = MockClient([[]])

    result = supabase_incident_manager.get_incident(
        client,
        "missing-id",
    )

    assert result is None


def test_update_incident_status_success():
    updated_record = sample_record(
        status="resolved",
        history=[
            {
                "action": "STATUS_UPDATED",
                "changed_by": "admin-123",
                "old_status": "REPORTED",
                "new_status": "RESOLVED",
            }
        ],
    )

    client = MockClient([
        [sample_record()],
        [updated_record],
    ])

    result = supabase_incident_manager.update_incident_status(
        client,
        "admin-123",
        "incident-123",
        "RESOLVED",
    )

    assert result["status"] == "RESOLVED"

    update_payload = client.queries[1].payload

    assert update_payload["status"] == "resolved"
    assert update_payload["history"][-1]["action"] == "STATUS_UPDATED"
    assert update_payload["history"][-1]["new_status"] == "RESOLVED"


def test_update_incident_status_not_found():
    client = MockClient([[]])

    with pytest.raises(ValueError, match="Incident not found."):
        supabase_incident_manager.update_incident_status(
            client,
            "user-123",
            "missing-id",
            "RESOLVED",
        )


def test_update_incident_status_failure():
    client = MockClient([
        [sample_record()],
        [],
    ])

    with pytest.raises(
        RuntimeError,
        match="Incident status update failed."
    ):
        supabase_incident_manager.update_incident_status(
            client,
            "admin-123",
            "incident-123",
            "RESOLVED",
        )


def test_assign_incident_success():
    updated_record = sample_record(
        assigned_to="admin-456",
        history=[
            {
                "action": "ASSIGNED",
                "changed_by": "admin-123",
                "old_assignee": "admin-123",
                "new_assignee": "admin-456",
            }
        ],
    )

    client = MockClient([
        [sample_record()],
        [updated_record],
    ])

    result = supabase_incident_manager.assign_incident(
        client,
        "admin-123",
        "incident-123",
        "admin-456",
    )

    assert result["assigned_to"] == "admin-456"

    update_payload = client.queries[1].payload

    assert update_payload["assigned_to"] == "admin-456"
    assert update_payload["history"][-1]["action"] == "ASSIGNED"


def test_assign_incident_not_found():
    client = MockClient([[]])

    with pytest.raises(ValueError, match="Incident not found."):
        supabase_incident_manager.assign_incident(
            client,
            "admin-123",
            "missing-id",
            "admin-456",
        )


def test_assign_incident_failure():
    client = MockClient([
        [sample_record()],
        [],
    ])

    with pytest.raises(
        RuntimeError,
        match="Incident assignment failed."
    ):
        supabase_incident_manager.assign_incident(
            client,
            "admin-123",
            "incident-123",
            "admin-456",
        )
