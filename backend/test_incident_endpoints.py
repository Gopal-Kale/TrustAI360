
import pytest
from fastapi import HTTPException

import main


@pytest.fixture
def current_user():
    return {
        "user_id": "test-user-123",
        "organization_id": "org-123",
        "client": object()
    }


@pytest.fixture
def incident_data():
    return {
        "id": "incident-123",
        "incident_id": "incident-123",
        "title": "Test Security Incident",
        "description": "Test description",
        "severity": "HIGH",
        "status": "REPORTED",
        "assigned_to": "user-456",
        "history": [
            {"action": "CREATED"},
            {"action": "STATUS_UPDATED"}
        ]
    }


# ==========================================
# CREATE INCIDENT
# ==========================================

def test_create_incident_success(
    monkeypatch, current_user, incident_data
):
    monkeypatch.setattr(
        main.supabase_incident_manager,
        "create_incident",
        lambda **kwargs: incident_data
    )

    audit_calls = []
    monkeypatch.setattr(
        main,
        "record_audit",
        lambda *args, **kwargs: audit_calls.append(args)
    )

    request = main.IncidentCreateRequest(
        title="Test Security Incident",
        description="Test description",
        severity="HIGH",
        assigned_to="user-456"
    )

    result = main.create_incident(
        request=request,
        current_user=current_user
    )

    assert result["status"] == "success"
    assert result["incident"] == incident_data
    assert len(audit_calls) == 1


def test_create_incident_without_incident_id(
    monkeypatch, current_user
):
    monkeypatch.setattr(
        main.supabase_incident_manager,
        "create_incident",
        lambda **kwargs: {"title": "Test"}
    )

    with pytest.raises(HTTPException) as exc:
        main.create_incident(
            request=main.IncidentCreateRequest(
                title="Test",
                description="Description",
                severity="HIGH",
                assigned_to="user-456"
            ),
            current_user=current_user
        )

    assert exc.value.status_code == 500
    assert exc.value.detail == "Failed to create incident."


def test_create_incident_value_error(
    monkeypatch, current_user
):
    def raise_error(**kwargs):
        raise ValueError("Invalid incident data.")

    monkeypatch.setattr(
        main.supabase_incident_manager,
        "create_incident",
        raise_error
    )

    with pytest.raises(HTTPException) as exc:
        main.create_incident(
            request=main.IncidentCreateRequest(
                title="Test",
                description="Description",
                severity="HIGH",
                assigned_to="user-456"
            ),
            current_user=current_user
        )

    assert exc.value.status_code == 400
    assert exc.value.detail == "Invalid incident data."


def test_create_incident_database_error(
    monkeypatch, current_user
):
    def raise_error(**kwargs):
        raise RuntimeError("Database failure")

    monkeypatch.setattr(
        main.supabase_incident_manager,
        "create_incident",
        raise_error
    )

    with pytest.raises(HTTPException) as exc:
        main.create_incident(
            request=main.IncidentCreateRequest(
                title="Test",
                description="Description",
                severity="HIGH",
                assigned_to="user-456"
            ),
            current_user=current_user
        )

    assert exc.value.status_code == 500
    assert exc.value.detail == "Failed to create incident."


def test_create_incident_audit_error(
    monkeypatch, current_user, incident_data
):
    monkeypatch.setattr(
        main.supabase_incident_manager,
        "create_incident",
        lambda **kwargs: incident_data
    )

    def raise_audit_error(*args, **kwargs):
        raise RuntimeError("Audit failure")

    monkeypatch.setattr(
        main,
        "record_audit",
        raise_audit_error
    )

    with pytest.raises(HTTPException) as exc:
        main.create_incident(
            request=main.IncidentCreateRequest(
                title="Test",
                description="Description",
                severity="HIGH",
                assigned_to="user-456"
            ),
            current_user=current_user
        )

    assert exc.value.status_code == 500


# ==========================================
# GET ALL INCIDENTS
# ==========================================

def test_get_all_incidents_success(
    monkeypatch, current_user, incident_data
):
    incidents = [incident_data]

    monkeypatch.setattr(
        main.supabase_incident_manager,
        "get_all_incidents",
        lambda **kwargs: incidents
    )

    result = main.get_all_incidents(
        current_user=current_user
    )

    assert result["status"] == "success"
    assert result["total_incidents"] == 1
    assert result["incidents"] == incidents


def test_get_all_incidents_empty(
    monkeypatch, current_user
):
    monkeypatch.setattr(
        main.supabase_incident_manager,
        "get_all_incidents",
        lambda **kwargs: []
    )

    result = main.get_all_incidents(
        current_user=current_user
    )

    assert result["total_incidents"] == 0
    assert result["incidents"] == []


def test_get_all_incidents_database_error(
    monkeypatch, current_user
):
    def raise_error(**kwargs):
        raise RuntimeError("Database failure")

    monkeypatch.setattr(
        main.supabase_incident_manager,
        "get_all_incidents",
        raise_error
    )

    with pytest.raises(HTTPException) as exc:
        main.get_all_incidents(
            current_user=current_user
        )

    assert exc.value.status_code == 500
    assert exc.value.detail == "Failed to fetch incidents."


# ==========================================
# GET SINGLE INCIDENT
# ==========================================

def test_get_incident_success(
    monkeypatch, current_user, incident_data
):
    monkeypatch.setattr(
        main.supabase_incident_manager,
        "get_incident",
        lambda **kwargs: incident_data
    )

    result = main.get_incident(
        incident_id="incident-123",
        current_user=current_user
    )

    assert result["status"] == "success"
    assert result["incident"] == incident_data


def test_get_incident_not_found(
    monkeypatch, current_user
):
    monkeypatch.setattr(
        main.supabase_incident_manager,
        "get_incident",
        lambda **kwargs: None
    )

    with pytest.raises(HTTPException) as exc:
        main.get_incident(
            incident_id="missing-id",
            current_user=current_user
        )

    assert exc.value.status_code == 404
    assert exc.value.detail == "Incident not found."


def test_get_incident_database_error(
    monkeypatch, current_user
):
    def raise_error(**kwargs):
        raise RuntimeError("Database failure")

    monkeypatch.setattr(
        main.supabase_incident_manager,
        "get_incident",
        raise_error
    )

    with pytest.raises(HTTPException) as exc:
        main.get_incident(
            incident_id="incident-123",
            current_user=current_user
        )

    assert exc.value.status_code == 500
    assert exc.value.detail == "Failed to fetch incident."


# ==========================================
# GET INCIDENT HISTORY
# ==========================================

def test_get_incident_history_success(
    monkeypatch, current_user, incident_data
):
    monkeypatch.setattr(
        main.supabase_incident_manager,
        "get_incident",
        lambda **kwargs: incident_data
    )

    result = main.get_incident_history(
        incident_id="incident-123",
        current_user=current_user
    )

    assert result["status"] == "success"
    assert result["incident_id"] == "incident-123"
    assert result["total_history_records"] == 2
    assert len(result["history"]) == 2


def test_get_incident_history_empty(
    monkeypatch, current_user
):
    incident = {"id": "incident-123"}

    monkeypatch.setattr(
        main.supabase_incident_manager,
        "get_incident",
        lambda **kwargs: incident
    )

    result = main.get_incident_history(
        incident_id="incident-123",
        current_user=current_user
    )

    assert result["total_history_records"] == 0
    assert result["history"] == []


def test_get_incident_history_not_found(
    monkeypatch, current_user
):
    monkeypatch.setattr(
        main.supabase_incident_manager,
        "get_incident",
        lambda **kwargs: None
    )

    with pytest.raises(HTTPException) as exc:
        main.get_incident_history(
            incident_id="missing-id",
            current_user=current_user
        )

    assert exc.value.status_code == 404


def test_get_incident_history_database_error(
    monkeypatch, current_user
):
    def raise_error(**kwargs):
        raise RuntimeError("Database failure")

    monkeypatch.setattr(
        main.supabase_incident_manager,
        "get_incident",
        raise_error
    )

    with pytest.raises(HTTPException) as exc:
        main.get_incident_history(
            incident_id="incident-123",
            current_user=current_user
        )

    assert exc.value.status_code == 500
    assert exc.value.detail == "Failed to fetch incident history."


# ==========================================
# UPDATE INCIDENT STATUS
# ==========================================

def test_update_incident_status_success(
    monkeypatch, current_user, incident_data
):
    monkeypatch.setattr(
        main.supabase_incident_manager,
        "update_incident_status",
        lambda **kwargs: incident_data
    )

    audit_calls = []
    monkeypatch.setattr(
        main,
        "record_audit",
        lambda *args, **kwargs: audit_calls.append(args)
    )

    request = main.IncidentStatusRequest(
        status="INVESTIGATING"
    )

    result = main.update_incident_status(
        incident_id="incident-123",
        request=request,
        current_user=current_user
    )

    assert result["status"] == "success"
    assert result["incident"] == incident_data
    assert len(audit_calls) == 1


def test_update_incident_status_not_found(
    monkeypatch, current_user
):
    monkeypatch.setattr(
        main.supabase_incident_manager,
        "update_incident_status",
        lambda **kwargs: None
    )

    request = main.IncidentStatusRequest(
        status="INVESTIGATING"
    )

    with pytest.raises(HTTPException) as exc:
        main.update_incident_status(
            incident_id="missing-id",
            request=request,
            current_user=current_user
        )

    assert exc.value.status_code == 404


def test_update_incident_status_value_error(
    monkeypatch, current_user
):
    def raise_error(**kwargs):
        raise ValueError("Invalid status.")

    monkeypatch.setattr(
        main.supabase_incident_manager,
        "update_incident_status",
        raise_error
    )

    request = main.IncidentStatusRequest(
        status="INVESTIGATING"
    )

    with pytest.raises(HTTPException) as exc:
        main.update_incident_status(
            incident_id="incident-123",
            request=request,
            current_user=current_user
        )

    assert exc.value.status_code == 404
    assert exc.value.detail == "Invalid status."


def test_update_incident_status_database_error(
    monkeypatch, current_user
):
    def raise_error(**kwargs):
        raise RuntimeError("Database failure")

    monkeypatch.setattr(
        main.supabase_incident_manager,
        "update_incident_status",
        raise_error
    )

    request = main.IncidentStatusRequest(
        status="INVESTIGATING"
    )

    with pytest.raises(HTTPException) as exc:
        main.update_incident_status(
            incident_id="incident-123",
            request=request,
            current_user=current_user
        )

    assert exc.value.status_code == 500
    assert exc.value.detail == "Failed to update incident status."


def test_update_incident_status_audit_error(
    monkeypatch, current_user, incident_data
):
    monkeypatch.setattr(
        main.supabase_incident_manager,
        "update_incident_status",
        lambda **kwargs: incident_data
    )

    def raise_audit_error(*args, **kwargs):
        raise RuntimeError("Audit failure")

    monkeypatch.setattr(
        main,
        "record_audit",
        raise_audit_error
    )

    request = main.IncidentStatusRequest(
        status="INVESTIGATING"
    )

    with pytest.raises(HTTPException) as exc:
        main.update_incident_status(
            incident_id="incident-123",
            request=request,
            current_user=current_user
        )

    assert exc.value.status_code == 500


# ==========================================
# ASSIGN INCIDENT
# ==========================================

def test_assign_incident_success(
    monkeypatch, current_user, incident_data
):
    monkeypatch.setattr(
        main.supabase_incident_manager,
        "assign_incident",
        lambda **kwargs: incident_data
    )

    audit_calls = []
    monkeypatch.setattr(
        main,
        "record_audit",
        lambda *args, **kwargs: audit_calls.append(args)
    )

    request = main.IncidentAssignmentRequest(
        assigned_to="user-456"
    )

    result = main.assign_incident(
        incident_id="incident-123",
        request=request,
        current_user=current_user
    )

    assert result["status"] == "success"
    assert result["incident"] == incident_data
    assert len(audit_calls) == 1


def test_assign_incident_not_found(
    monkeypatch, current_user
):
    monkeypatch.setattr(
        main.supabase_incident_manager,
        "assign_incident",
        lambda **kwargs: None
    )

    request = main.IncidentAssignmentRequest(
        assigned_to="user-456"
    )

    with pytest.raises(HTTPException) as exc:
        main.assign_incident(
            incident_id="missing-id",
            request=request,
            current_user=current_user
        )

    assert exc.value.status_code == 404


def test_assign_incident_value_error(
    monkeypatch, current_user
):
    def raise_error(**kwargs):
        raise ValueError("Invalid assignee.")

    monkeypatch.setattr(
        main.supabase_incident_manager,
        "assign_incident",
        raise_error
    )

    request = main.IncidentAssignmentRequest(
        assigned_to="user-456"
    )

    with pytest.raises(HTTPException) as exc:
        main.assign_incident(
            incident_id="incident-123",
            request=request,
            current_user=current_user
        )

    assert exc.value.status_code == 404
    assert exc.value.detail == "Invalid assignee."


def test_assign_incident_database_error(
    monkeypatch, current_user
):
    def raise_error(**kwargs):
        raise RuntimeError("Database failure")

    monkeypatch.setattr(
        main.supabase_incident_manager,
        "assign_incident",
        raise_error
    )

    request = main.IncidentAssignmentRequest(
        assigned_to="user-456"
    )

    with pytest.raises(HTTPException) as exc:
        main.assign_incident(
            incident_id="incident-123",
            request=request,
            current_user=current_user
        )

    assert exc.value.status_code == 500
    assert exc.value.detail == "Failed to assign incident."


def test_assign_incident_audit_error(
    monkeypatch, current_user, incident_data
):
    monkeypatch.setattr(
        main.supabase_incident_manager,
        "assign_incident",
        lambda **kwargs: incident_data
    )

    def raise_audit_error(*args, **kwargs):
        raise RuntimeError("Audit failure")

    monkeypatch.setattr(
        main,
        "record_audit",
        raise_audit_error
    )

    request = main.IncidentAssignmentRequest(
        assigned_to="user-456"
    )

    with pytest.raises(HTTPException) as exc:
        main.assign_incident(
            incident_id="incident-123",
            request=request,
            current_user=current_user
        )

    assert exc.value.status_code == 500
def test_create_incident_http_exception(
    monkeypatch, current_user
):
    def raise_http_exception(**kwargs):
        raise HTTPException(
            status_code=403,
            detail="Access denied."
        )

    monkeypatch.setattr(
        main.supabase_incident_manager,
        "create_incident",
        raise_http_exception
    )

    request = main.IncidentCreateRequest(
        title="Test Incident",
        description="Test description",
        severity="HIGH",
        assigned_to="user-456"
    )

    with pytest.raises(HTTPException) as exc:
        main.create_incident(
            request=request,
            current_user=current_user
        )

    assert exc.value.status_code == 403
    assert exc.value.detail == "Access denied."