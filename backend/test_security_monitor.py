
from engine.security_monitor import SecurityMonitor


def test_log_security_event():
    monitor = SecurityMonitor()

    event = monitor.log_event(
        user_id="user_001",
        event_type="PROMPT_INJECTION",
        risk_level="HIGH",
        description="Prompt injection attempt detected."
    )

    assert event["user_id"] == "user_001"
    assert event["event_type"] == "PROMPT_INJECTION"
    assert event["risk_level"] == "HIGH"
    assert event["event_id"] == 1


def test_get_all_events():
    monitor = SecurityMonitor()

    monitor.log_event(
        "user_001", "UNSAFE_REQUEST", "HIGH", "Unsafe request."
    )

    events = monitor.get_all_events()

    assert len(events) == 1


def test_get_user_events():
    monitor = SecurityMonitor()

    monitor.log_event(
        "user_001", "PROMPT_INJECTION", "HIGH", "Attack detected."
    )

    monitor.log_event(
        "user_002", "NORMAL_ACTIVITY", "LOW", "Normal activity."
    )

    events = monitor.get_user_events("user_001")

    assert len(events) == 1
    assert events[0]["user_id"] == "user_001"


def test_suspicious_activity_detected():
    monitor = SecurityMonitor()

    for _ in range(5):
        monitor.log_event(
            "user_001",
            "PROMPT_INJECTION",
            "HIGH",
            "Repeated attack."
        )

    result = monitor.detect_suspicious_activity("user_001")

    assert result["suspicious_activity"] is True
    assert result["total_events"] == 5


def test_no_suspicious_activity():
    monitor = SecurityMonitor()

    monitor.log_event(
        "user_001", "NORMAL_ACTIVITY", "LOW", "Normal request."
    )

    result = monitor.detect_suspicious_activity("user_001")

    assert result["suspicious_activity"] is False
