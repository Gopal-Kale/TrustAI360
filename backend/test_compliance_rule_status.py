
import pytest
from unittest.mock import MagicMock

from fastapi import HTTPException

import main


class FakeResponse:
    def __init__(self, data=None):
        self.data = data


class FakeQuery:
    def __init__(self, responses):
        self.responses = responses

    def update(self, data):
        self.update_data = data
        return self

    def eq(self, *args):
        return self

    def execute(self):
        if not self.responses:
            return FakeResponse([])

        result = self.responses.pop(0)

        if isinstance(result, Exception):
            raise result

        return FakeResponse(result)


class FakeClient:
    def __init__(self, responses):
        self.responses = responses

    def table(self, name):
        return FakeQuery(self.responses)


@pytest.fixture
def current_user():
    return {
        "user_id": "test-user-123",
        "client": FakeClient([]),
    }


def test_update_compliance_rule_status_activate(
    current_user, monkeypatch
):
    rule = {
        "id": "rule-123",
        "is_active": True,
    }

    current_user["client"] = FakeClient([[rule]])

    audit = MagicMock()
    monkeypatch.setattr(main, "record_audit", audit)

    request = main.ComplianceRuleStatusRequest(
        is_active=True
    )

    result = main.update_compliance_rule_status(
        "rule-123", request, current_user
    )

    assert result["status"] == "success"
    assert result["message"] == (
        "Compliance rule activated successfully."
    )
    assert result["rule"] == rule

    audit.assert_called_once_with(
        current_user,
        "COMPLIANCE_RULE_STATUS_UPDATED",
        "compliance_rule",
        "rule-123",
        {"is_active": True},
    )


def test_update_compliance_rule_status_deactivate(
    current_user, monkeypatch
):
    rule = {
        "id": "rule-123",
        "is_active": False,
    }

    current_user["client"] = FakeClient([[rule]])

    audit = MagicMock()
    monkeypatch.setattr(main, "record_audit", audit)

    request = main.ComplianceRuleStatusRequest(
        is_active=False
    )

    result = main.update_compliance_rule_status(
        "rule-123", request, current_user
    )

    assert result["status"] == "success"
    assert result["message"] == (
        "Compliance rule deactivated successfully."
    )
    assert result["rule"] == rule
    audit.assert_called_once()


def test_update_compliance_rule_status_not_found(
    current_user, monkeypatch
):
    current_user["client"] = FakeClient([[]])

    audit = MagicMock()
    monkeypatch.setattr(main, "record_audit", audit)

    request = main.ComplianceRuleStatusRequest(
        is_active=True
    )

    with pytest.raises(HTTPException) as exc:
        main.update_compliance_rule_status(
            "missing-rule", request, current_user
        )

    assert exc.value.status_code == 404
    assert exc.value.detail == "Compliance rule not found."
    audit.assert_not_called()


def test_update_compliance_rule_status_database_error(
    current_user, monkeypatch
):
    current_user["client"] = FakeClient([
        Exception("Database error")
    ])

    audit = MagicMock()
    monkeypatch.setattr(main, "record_audit", audit)

    request = main.ComplianceRuleStatusRequest(
        is_active=True
    )

    with pytest.raises(HTTPException) as exc:
        main.update_compliance_rule_status(
            "rule-123", request, current_user
        )

    assert exc.value.status_code == 500
    assert exc.value.detail == (
        "Failed to update compliance rule status."
    )
    audit.assert_not_called()


def test_update_compliance_rule_status_audit_error(
    current_user, monkeypatch
):
    rule = {
        "id": "rule-123",
        "is_active": True,
    }

    current_user["client"] = FakeClient([[rule]])

    audit = MagicMock(
        side_effect=Exception("Audit error")
    )
    monkeypatch.setattr(main, "record_audit", audit)

    request = main.ComplianceRuleStatusRequest(
        is_active=True
    )

    with pytest.raises(HTTPException) as exc:
        main.update_compliance_rule_status(
            "rule-123", request, current_user
        )

    assert exc.value.status_code == 500
    assert exc.value.detail == (
        "Failed to update compliance rule status."
    )
    audit.assert_called_once()

