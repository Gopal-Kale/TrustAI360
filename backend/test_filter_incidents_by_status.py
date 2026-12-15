
import pytest

from engine.incident_manager import IncidentManager


@pytest.fixture
def manager():
    return IncidentManager()


def test_create_incident(manager):
    incident = manager.create_incident(
        title="Prompt Injection Attack",
        description="Suspicious prompt injection detected.",
        severity="HIGH",
        reported_by="user_001"
    )

    assert incident["incident_id"] == 1
    assert incident["severity"] == "HIGH"
    assert incident["status"] == "OPEN"


def test_severity_case_normalization(manager):
    incident = manager.create_incident(
        title="Security Event",
        description="Test incident.",
        severity="critical",
        reported_by="user_001"
    )

    assert incident["severity"] == "CRITICAL"


def test_invalid_severity(manager):
    with pytest.raises(ValueError):
        manager.create_incident(
            title="Test",
            description="Test description",
            severity="INVALID",
            reported_by="user_001"
        )


def test_empty_title(manager):
    with pytest.raises(ValueError):
        manager.create_incident(
            title=" ",
            description="Test description",
            severity="LOW",
            reported_by="user_001"
        )


def test_empty_description(manager):
    with pytest.raises(ValueError):
        manager.create_incident(
            title="Test",
            description=" ",
            severity="LOW",
            reported_by="user_001"
        )


def test_get_all_incidents(manager):
    manager.create_incident(
        "Incident 1", "Description 1", "LOW", "user_001"
    )
    manager.create_incident(
        "Incident 2", "Description 2", "HIGH", "user_002"
    )

    assert len(manager.get_all_incidents()) == 2


def test_get_incident(manager):
    manager.create_incident(
        "Test Incident", "Description", "MEDIUM", "user_001"
    )

    incident = manager.get_incident(1)

    assert incident is not None
    assert incident["title"] == "Test Incident"


def test_update_incident_status(manager):
    manager.create_incident(
        "Test Incident", "Description", "HIGH", "user_001"
    )

    incident = manager.update_incident_status(1, "INVESTIGATING")

    assert incident["status"] == "INVESTIGATING"
    assert len(incident["history"]) == 2


def test_invalid_incident_status(manager):
    manager.create_incident(
        "Test Incident", "Description", "HIGH", "user_001"
    )

    with pytest.raises(ValueError):
        manager.update_incident_status(1, "INVALID")


def test_assign_incident(manager):
    manager.create_incident(
        "Test Incident", "Description", "HIGH", "user_001"
    )

    incident = manager.assign_incident(1, "admin_001")

    assert incident["assigned_to"] == "admin_001"
    assert len(incident["history"]) == 2


def test_empty_assignee(manager):
    manager.create_incident(
        "Test Incident", "Description", "HIGH", "user_001"
    )

    with pytest.raises(ValueError):
        manager.assign_incident(1, " ")


def test_incident_not_found(manager):
    with pytest.raises(ValueError):
        manager.update_incident_status(999, "RESOLVED")


def test_filter_incidents_by_severity(manager):
    manager.create_incident(
        "Incident 1", "Description 1", "HIGH", "user_001"
    )
    manager.create_incident(
        "Incident 2", "Description 2", "LOW", "user_002"
    )

    result = manager.filter_incidents(severity="HIGH")

    assert len(result) == 1
    assert result[0]["severity"] == "HIGH"


def test_filter_incidents_by_status(manager):
    manager.create_incident(
        "Incident 1", "Description 1", "HIGH", "user_001"
    )
    manager.create_incident(
        "Incident 2", "Description 2", "LOW", "user_002"
    )

    manager.update_incident_status(1, "RESOLVED")

    result = manager.filter_incidents(status="OPEN")

    assert len(result) == 1
    assert result[0]["incident_id"] == 2
    assert result[0]["status"] == "OPEN"


def test_filter_incidents_by_severity_and_status(manager):
    manager.create_incident(
        "Incident 1", "Description 1", "HIGH", "user_001"
    )
    manager.create_incident(
        "Incident 2", "Description 2", "HIGH", "user_002"
    )
    manager.create_incident(
        "Incident 3", "Description 3", "LOW", "user_003"
    )

    manager.update_incident_status(1, "RESOLVED")

    result = manager.filter_incidents(
        severity="HIGH",
        status="RESOLVED"
    )

    assert len(result) == 1
    assert result[0]["incident_id"] == 1


def test_filter_incidents_without_filters(manager):
    manager.create_incident(
        "Incident 1", "Description 1", "HIGH", "user_001"
    )
    manager.create_incident(
        "Incident 2", "Description 2", "LOW", "user_002"
    )

    result = manager.filter_incidents()

    assert len(result) == 2
def test_incident_statistics_empty(manager):
    result = manager.get_incident_statistics()

    assert result["total_incidents"] == 0
    assert result["open_incidents"] == 0
    assert result["critical_incidents"] == 0


def test_total_incidents_statistics(manager):
    manager.create_incident(
        "Incident 1", "Description 1", "HIGH", "user_001"
    )
    manager.create_incident(
        "Incident 2", "Description 2", "LOW", "user_002"
    )

    result = manager.get_incident_statistics()

    assert result["total_incidents"] == 2


def test_open_incidents_statistics(manager):
    manager.create_incident(
        "Incident 1", "Description 1", "HIGH", "user_001"
    )
    manager.create_incident(
        "Incident 2", "Description 2", "LOW", "user_002"
    )
    manager.update_incident_status(2, "RESOLVED")

    result = manager.get_incident_statistics()

    assert result["open_incidents"] == 1


def test_investigating_incidents_statistics(manager):
    manager.create_incident(
        "Incident 1", "Description 1", "HIGH", "user_001"
    )
    manager.update_incident_status(1, "INVESTIGATING")

    result = manager.get_incident_statistics()

    assert result["investigating_incidents"] == 1


def test_resolved_and_closed_statistics(manager):
    manager.create_incident(
        "Incident 1", "Description 1", "HIGH", "user_001"
    )
    manager.create_incident(
        "Incident 2", "Description 2", "LOW", "user_002"
    )

    manager.update_incident_status(1, "RESOLVED")
    manager.update_incident_status(2, "CLOSED")

    result = manager.get_incident_statistics()

    assert result["resolved_incidents"] == 1
    assert result["closed_incidents"] == 1


def test_critical_incidents_statistics(manager):
    manager.create_incident(
        "Critical Incident", "Critical issue", "CRITICAL", "user_001"
    )
    manager.create_incident(
        "Normal Incident", "Normal issue", "LOW", "user_002"
    )

    result = manager.get_incident_statistics()

    assert result["critical_incidents"] == 1
    
def test_search_incident_by_title(manager):
    manager.create_incident(
        "Prompt Injection Attack",
        "Suspicious activity detected.",
        "HIGH",
        "user_001"
    )

    result = manager.search_incidents("Prompt Injection")

    assert len(result) == 1
    assert result[0]["title"] == "Prompt Injection Attack"


def test_search_incident_by_description(manager):
    manager.create_incident(
        "Security Event",
        "Unauthorized access detected.",
        "CRITICAL",
        "user_001"
    )

    result = manager.search_incidents("Unauthorized access")

    assert len(result) == 1


def test_search_case_insensitive(manager):
    manager.create_incident(
        "Database Attack",
        "Suspicious database activity.",
        "HIGH",
        "user_001"
    )

    result = manager.search_incidents("DATABASE")

    assert len(result) == 1


def test_search_partial_keyword(manager):
    manager.create_incident(
        "Authentication Failure",
        "Multiple failed login attempts.",
        "MEDIUM",
        "user_001"
    )

    result = manager.search_incidents("Authent")

    assert len(result) == 1


def test_search_no_match(manager):
    manager.create_incident(
        "Security Event",
        "Suspicious activity.",
        "HIGH",
        "user_001"
    )

    result = manager.search_incidents("Payment")

    assert result == []
def test_search_empty_keyword(manager):
    manager.create_incident(
        "Security Event",
        "Suspicious activity detected.",
        "HIGH",
        "user_001"
    )

    result = manager.search_incidents("")

    assert result == []


def test_assign_incident_not_found(manager):
    with pytest.raises(ValueError, match="Incident not found."):
        manager.assign_incident(999, "admin_001")