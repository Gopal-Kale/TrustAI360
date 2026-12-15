
import pytest

from engine.security_alerts import SecurityAlertEngine


def test_generate_high_risk_alert():
    engine = SecurityAlertEngine()

    result = engine.generate_alert(
        "user_001",
        "HIGH",
        "PROMPT_INJECTION",
        "High-risk attack detected."
    )

    assert result["alert_generated"] is True
    assert result["alert"]["risk_level"] == "HIGH"
    assert result["alert"]["status"] == "OPEN"


def test_generate_critical_risk_alert():
    engine = SecurityAlertEngine()

    result = engine.generate_alert(
        "user_001",
        "CRITICAL",
        "UNSAFE_REQUEST",
        "Critical attack detected."
    )

    assert result["alert_generated"] is True
    assert result["alert"]["risk_level"] == "CRITICAL"


def test_no_alert_for_low_risk():
    engine = SecurityAlertEngine()

    result = engine.generate_alert(
        "user_001",
        "LOW",
        "NORMAL_ACTIVITY",
        "Normal request."
    )

    assert result["alert_generated"] is False


def test_get_all_alerts():
    engine = SecurityAlertEngine()

    engine.generate_alert(
        "user_001", "HIGH", "ATTACK", "Attack detected."
    )

    assert len(engine.get_all_alerts()) == 1


def test_get_user_alerts():
    engine = SecurityAlertEngine()

    engine.generate_alert(
        "user_001", "HIGH", "ATTACK", "Attack detected."
    )

    engine.generate_alert(
        "user_002", "CRITICAL", "ATTACK", "Critical attack."
    )

    alerts = engine.get_user_alerts("user_001")

    assert len(alerts) == 1
    assert alerts[0]["user_id"] == "user_001"


def test_update_alert_status():
    engine = SecurityAlertEngine()

    result = engine.generate_alert(
        "user_001", "HIGH", "ATTACK", "Attack detected."
    )

    alert_id = result["alert"]["alert_id"]

    updated = engine.update_alert_status(
        alert_id, "RESOLVED"
    )

    assert updated["status"] == "RESOLVED"


def test_invalid_alert_status():
    engine = SecurityAlertEngine()

    with pytest.raises(ValueError):
        engine.update_alert_status(1, "INVALID")


def test_invalid_risk_level():
    engine = SecurityAlertEngine()

    with pytest.raises(ValueError):
        engine.generate_alert(
            "user_001", "UNKNOWN", "ATTACK", "Invalid risk."
        )


def test_alert_not_found():
    engine = SecurityAlertEngine()

    with pytest.raises(ValueError):
        engine.update_alert_status(999, "RESOLVED")
