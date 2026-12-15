
import pytest
from fastapi import HTTPException
from unittest.mock import MagicMock

import main


class FakeResponse:
    def __init__(self, data=None):
        self.data = data


class FakeQuery:
    def __init__(self, data=None, error=None):
        self.data = data
        self.error = error

    def select(self, *args, **kwargs):
        return self

    def order(self, *args, **kwargs):
        return self

    def limit(self, *args, **kwargs):
        return self

    def eq(self, *args, **kwargs):
        return self

    def execute(self):
        if self.error:
            raise self.error
        return FakeResponse(self.data)


class FakeClient:
    def __init__(self, data=None, error=None):
        self.data = data
        self.error = error

    def table(self, name):
        return FakeQuery(self.data, self.error)


@pytest.fixture
def current_user():
    return {
        "user_id": "test-user-123",
        "organization_id": "test-org-123",
        "client": FakeClient()
    }


# ==========================================
# GENERAL API TESTS
# ==========================================

def test_home():
    result = main.home()

    assert result["status"] == "running"
    assert result["message"] == "Welcome to TrustAI 360 API"


def test_health_check():
    result = main.health_check()

    assert result["status"] == "healthy"
    assert "English" in result["supported_languages"]
    assert "Hindi" in result["supported_languages"]
    assert "Marathi" in result["supported_languages"]


def test_database_check_success(monkeypatch):
    monkeypatch.setattr(
        main,
        "supabase",
        FakeClient(data=[{"id": 1}])
    )

    result = main.database_check()

    assert result["status"] == "success"
    assert result["table"] == "news_articles"


def test_database_check_failure(monkeypatch):
    monkeypatch.setattr(
        main,
        "supabase",
        FakeClient(error=Exception("Database error"))
    )

    with pytest.raises(HTTPException) as exc:
        main.database_check()

    assert exc.value.status_code == 500


# ==========================================
# AUTHENTICATION RESPONSE TESTS
# ==========================================

def test_get_current_user(current_user):
    result = main.get_current_user(current_user)

    assert result["status"] == "success"
    assert result["user_id"] == "test-user-123"
    assert result["organization_id"] == "test-org-123"


# ==========================================
# AUDIT LOG TESTS
# ==========================================

def test_record_audit_success(monkeypatch, current_user):
    mock_log = MagicMock(return_value={"id": "audit-1"})

    monkeypatch.setattr(main.audit_logger, "log", mock_log)

    result = main.record_audit(
        current_user,
        "TEST_ACTION",
        "test_entity",
        "entity-1",
        {"source": "test"}
    )

    assert result == {"id": "audit-1"}
    mock_log.assert_called_once()


def test_record_audit_default_metadata(monkeypatch, current_user):
    mock_log = MagicMock(return_value={"id": "audit-2"})

    monkeypatch.setattr(main.audit_logger, "log", mock_log)

    main.record_audit(
        current_user,
        "TEST_ACTION",
        "test_entity",
        "entity-2"
    )

    assert mock_log.call_args.kwargs["metadata"] == {}


def test_record_audit_failure(monkeypatch, current_user):
    def fail_log(**kwargs):
        raise RuntimeError("Audit database error")

    monkeypatch.setattr(main.audit_logger, "log", fail_log)

    with pytest.raises(HTTPException) as exc:
        main.record_audit(
            current_user,
            "TEST_ACTION",
            "test_entity",
            "entity-3"
        )

    assert exc.value.status_code == 500


def test_get_audit_logs_success(current_user):
    current_user["client"] = FakeClient(
        data=[{"id": "1"}, {"id": "2"}]
    )

    result = main.get_audit_logs(current_user)

    assert result["status"] == "success"
    assert result["total_logs"] == 2


def test_get_audit_logs_empty(current_user):
    current_user["client"] = FakeClient(data=None)

    result = main.get_audit_logs(current_user)

    assert result["total_logs"] == 0
    assert result["audit_logs"] == []


def test_get_audit_logs_failure(current_user):
    current_user["client"] = FakeClient(
        error=Exception("Supabase error")
    )

    with pytest.raises(HTTPException) as exc:
        main.get_audit_logs(current_user)

    assert exc.value.status_code == 500


# ==========================================
# SECURITY MONITORING TESTS
# ==========================================

def test_create_security_event_success(monkeypatch, current_user):
    expected = {"id": 1, "risk_level": "HIGH"}

    mock_log = MagicMock(return_value=expected)

    monkeypatch.setattr(
        main.security_monitor,
        "log_event",
        mock_log
    )

    request = main.SecurityEventRequest(
        user_id="another-user",
        event_type="LOGIN",
        risk_level="high",
        description="Suspicious login"
    )

    result = main.create_security_event(request, current_user)

    assert result["status"] == "success"
    assert result["event"] == expected

    # Authenticated user ID must be used, not request.user_id.
    assert mock_log.call_args.kwargs["user_id"] == current_user["user_id"]
    assert mock_log.call_args.kwargs["risk_level"] == "HIGH"


def test_create_security_event_failure(monkeypatch, current_user):
    def fail(**kwargs):
        raise RuntimeError("Logging failed")

    monkeypatch.setattr(
        main.security_monitor,
        "log_event",
        fail
    )

    request = main.SecurityEventRequest(
        user_id="user-1",
        event_type="LOGIN",
        risk_level="HIGH",
        description="Test event"
    )

    with pytest.raises(HTTPException) as exc:
        main.create_security_event(request, current_user)

    assert exc.value.status_code == 500


def test_get_all_security_events(monkeypatch, current_user):
    events = [{"id": 1}, {"id": 2}]

    mock_get_events = MagicMock(return_value=events)

    monkeypatch.setattr(
        main.security_monitor,
        "get_user_events",
        mock_get_events
    )

    result = main.get_all_security_events(current_user)

    assert result["total_events"] == 2
    assert result["events"] == events
    mock_get_events.assert_called_once_with(current_user["user_id"])


def test_get_user_security_events(monkeypatch, current_user):
    events = [{"id": 1, "user_id": "test-user-123"}]

    monkeypatch.setattr(
        main.security_monitor,
        "get_user_events",
        MagicMock(return_value=events)
    )

    result = main.get_user_security_events(
        current_user["user_id"],
        current_user
    )

    assert result["user_id"] == current_user["user_id"]
    assert result["total_events"] == 1


def test_get_user_security_events_forbidden(current_user):
    with pytest.raises(HTTPException) as exc:
        main.get_user_security_events("another-user", current_user)

    assert exc.value.status_code == 403


def test_monitor_user_activity(monkeypatch, current_user):
    expected = {"suspicious": False}

    mock_monitor = MagicMock(return_value=expected)

    monkeypatch.setattr(
        main.security_monitor,
        "detect_suspicious_activity",
        mock_monitor
    )

    result = main.monitor_user_activity(
        current_user["user_id"],
        current_user
    )

    assert result["monitoring_result"] == expected
    mock_monitor.assert_called_once_with(current_user["user_id"])


def test_monitor_user_activity_forbidden(current_user):
    with pytest.raises(HTTPException) as exc:
        main.monitor_user_activity("another-user", current_user)

    assert exc.value.status_code == 403


# ==========================================
# SECURITY ALERT TESTS
# ==========================================

def test_create_security_alert_success(monkeypatch, current_user):
    expected = {"alert_id": 1}

    mock_generate = MagicMock(return_value=expected)

    monkeypatch.setattr(
        main.security_alert_engine,
        "generate_alert",
        mock_generate
    )

    request = main.SecurityAlertRequest(
        user_id="another-user",
        risk_level="HIGH",
        event_type="LOGIN",
        description="Suspicious login"
    )

    result = main.create_security_alert(request, current_user)

    assert result["status"] == "success"
    assert result["result"] == expected

    # Authenticated user ID must be used.
    assert mock_generate.call_args.kwargs["user_id"] == current_user["user_id"]


def test_create_security_alert_value_error(monkeypatch, current_user):
    def fail(**kwargs):
        raise ValueError("Invalid risk level")

    monkeypatch.setattr(
        main.security_alert_engine,
        "generate_alert",
        fail
    )

    request = main.SecurityAlertRequest(
        user_id="user-1",
        risk_level="HIGH",
        event_type="LOGIN",
        description="Test"
    )

    with pytest.raises(HTTPException) as exc:
        main.create_security_alert(request, current_user)

    assert exc.value.status_code == 400


def test_create_security_alert_server_error(monkeypatch, current_user):
    def fail(**kwargs):
        raise RuntimeError("Alert engine error")

    monkeypatch.setattr(
        main.security_alert_engine,
        "generate_alert",
        fail
    )

    request = main.SecurityAlertRequest(
        user_id="user-1",
        risk_level="HIGH",
        event_type="LOGIN",
        description="Test"
    )

    with pytest.raises(HTTPException) as exc:
        main.create_security_alert(request, current_user)

    assert exc.value.status_code == 500


def test_get_all_security_alerts(monkeypatch, current_user):
    alerts = [{"alert_id": 1}, {"alert_id": 2}]

    mock_get_alerts = MagicMock(return_value=alerts)

    monkeypatch.setattr(
        main.security_alert_engine,
        "get_user_alerts",
        mock_get_alerts
    )

    result = main.get_all_security_alerts(current_user)

    assert result["total_alerts"] == 2
    assert result["alerts"] == alerts
    mock_get_alerts.assert_called_once_with(current_user["user_id"])


def test_get_user_security_alerts(monkeypatch, current_user):
    alerts = [{"alert_id": 1, "user_id": "test-user-123"}]

    monkeypatch.setattr(
        main.security_alert_engine,
        "get_user_alerts",
        MagicMock(return_value=alerts)
    )

    result = main.get_user_security_alerts(
        current_user["user_id"],
        current_user
    )

    assert result["user_id"] == current_user["user_id"]
    assert result["total_alerts"] == 1


def test_get_user_security_alerts_forbidden(current_user):
    with pytest.raises(HTTPException) as exc:
        main.get_user_security_alerts("another-user", current_user)

    assert exc.value.status_code == 403


def test_update_security_alert_success(monkeypatch, current_user):
    expected = {"alert_id": 1, "user_id": current_user["user_id"], "status": "RESOLVED"}

    monkeypatch.setattr(
        main.security_alert_engine,
        "get_user_alerts",
        MagicMock(return_value=[expected])
    )

    mock_update = MagicMock(return_value=expected)

    monkeypatch.setattr(
        main.security_alert_engine,
        "update_alert_status",
        mock_update
    )

    request = main.AlertStatusRequest(status="resolved")

    result = main.update_security_alert(1, request, current_user)

    assert result["status"] == "success"
    assert result["alert"] == expected
    assert mock_update.call_args.kwargs["status"] == "RESOLVED"


def test_update_security_alert_not_found(monkeypatch, current_user):
    monkeypatch.setattr(
        main.security_alert_engine,
        "get_user_alerts",
        MagicMock(return_value=[])
    )

    request = main.AlertStatusRequest(status="RESOLVED")

    with pytest.raises(HTTPException) as exc:
        main.update_security_alert(999, request, current_user)

    assert exc.value.status_code == 404


def test_update_security_alert_invalid_status(monkeypatch, current_user):
    owned_alert = {
        "alert_id": 1,
        "user_id": current_user["user_id"],
        "status": "OPEN"
    }

    monkeypatch.setattr(
        main.security_alert_engine,
        "get_user_alerts",
        MagicMock(return_value=[owned_alert])
    )

    def fail(**kwargs):
        raise ValueError("Invalid alert status.")

    monkeypatch.setattr(
        main.security_alert_engine,
        "update_alert_status",
        fail
    )

    request = main.AlertStatusRequest(status="INVALID")

    with pytest.raises(HTTPException) as exc:
        main.update_security_alert(1, request, current_user)

    assert exc.value.status_code == 400


def test_update_security_alert_server_error(monkeypatch, current_user):
    owned_alert = {
        "alert_id": 1,
        "user_id": current_user["user_id"],
        "status": "OPEN"
    }

    monkeypatch.setattr(
        main.security_alert_engine,
        "get_user_alerts",
        MagicMock(return_value=[owned_alert])
    )

    def fail(**kwargs):
        raise RuntimeError("Update failed")

    monkeypatch.setattr(
        main.security_alert_engine,
        "update_alert_status",
        fail
    )

    request = main.AlertStatusRequest(status="RESOLVED")

    with pytest.raises(HTTPException) as exc:
        main.update_security_alert(1, request, current_user)

    assert exc.value.status_code == 500
