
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

    def select(self, *args):
        return self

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
        self.queries = []

    def table(self, name):
        query = FakeQuery(self.responses)
        self.queries.append(query)
        return query


@pytest.fixture
def current_user():
    return {
        "user_id": "test-user-123",
        "client": FakeClient([]),
    }


# GOVERNANCE DASHBOARD

def test_governance_dashboard_success(current_user):
    policies = [
        {"id": "p1", "is_active": True},
        {"id": "p2", "is_active": False},
        {"id": "p3", "is_active": True},
    ]

    rules = [
        {"id": "r1", "is_active": True},
        {"id": "r2", "is_active": False},
    ]

    evaluations = [
        {"id": "e1", "compliance_status": "COMPLIANT",
         "risk_level": "LOW"},
        {"id": "e2", "compliance_status": "NON_COMPLIANT",
         "risk_level": "HIGH"},
        {"id": "e3", "compliance_status": "COMPLIANT",
         "risk_level": "LOW"},
    ]

    current_user["client"] = FakeClient([
        policies,
        rules,
        evaluations,
    ])

    result = main.get_governance_dashboard(current_user)

    assert result["status"] == "success"

    dashboard = result["dashboard"]

    assert dashboard["policies"] == {
        "total": 3,
        "active": 2,
        "inactive": 1,
    }

    assert dashboard["compliance_rules"] == {
        "total": 2,
        "active": 1,
        "inactive": 1,
    }

    assert dashboard["evaluations"] == {
        "total": 3,
        "compliant": 2,
        "non_compliant": 1,
    }

    assert "generated_at" in result


def test_governance_dashboard_empty_data(current_user):
    current_user["client"] = FakeClient([
        [],
        [],
        [],
    ])

    result = main.get_governance_dashboard(current_user)

    assert result["status"] == "success"
    assert result["dashboard"]["policies"]["total"] == 0
    assert result["dashboard"]["policies"]["active"] == 0
    assert result["dashboard"]["policies"]["inactive"] == 0
    assert result["dashboard"]["compliance_rules"]["total"] == 0
    assert result["dashboard"]["evaluations"]["total"] == 0


def test_governance_dashboard_none_data(current_user):
    current_user["client"] = FakeClient([
        None,
        None,
        None,
    ])

    result = main.get_governance_dashboard(current_user)

    assert result["status"] == "success"
    assert result["dashboard"]["policies"]["total"] == 0
    assert result["dashboard"]["compliance_rules"]["total"] == 0
    assert result["dashboard"]["evaluations"]["total"] == 0


def test_governance_dashboard_database_error(current_user):
    current_user["client"] = FakeClient([
        Exception("Database error"),
    ])

    with pytest.raises(HTTPException) as exc:
        main.get_governance_dashboard(current_user)

    assert exc.value.status_code == 500
    assert exc.value.detail == (
        "Failed to fetch governance dashboard statistics."
    )


# GOVERNANCE POLICY STATUS

def test_update_policy_status_activate_success(
    current_user, monkeypatch
):
    policy = {
        "id": "policy-123",
        "is_active": True,
    }

    current_user["client"] = FakeClient([[policy]])

    audit = MagicMock()
    monkeypatch.setattr(main, "record_audit", audit)

    request = main.GovernancePolicyStatusRequest(
        is_active=True
    )

    result = main.update_governance_policy_status(
        "policy-123",
        request,
        current_user,
    )

    assert result["status"] == "success"
    assert result["message"] == (
        "Governance policy activated successfully."
    )
    assert result["policy"] == policy
    audit.assert_called_once_with(
        current_user,
        "GOVERNANCE_POLICY_STATUS_UPDATED",
        "governance_policy",
        "policy-123",
        {"is_active": True},
    )


def test_update_policy_status_deactivate_success(
    current_user, monkeypatch
):
    policy = {
        "id": "policy-123",
        "is_active": False,
    }

    current_user["client"] = FakeClient([[policy]])

    audit = MagicMock()
    monkeypatch.setattr(main, "record_audit", audit)

    request = main.GovernancePolicyStatusRequest(
        is_active=False
    )

    result = main.update_governance_policy_status(
        "policy-123",
        request,
        current_user,
    )

    assert result["status"] == "success"
    assert result["message"] == (
        "Governance policy deactivated successfully."
    )
    assert result["policy"] == policy
    audit.assert_called_once()


def test_update_policy_status_not_found(
    current_user, monkeypatch
):
    current_user["client"] = FakeClient([[]])

    audit = MagicMock()
    monkeypatch.setattr(main, "record_audit", audit)

    request = main.GovernancePolicyStatusRequest(
        is_active=True
    )

    with pytest.raises(HTTPException) as exc:
        main.update_governance_policy_status(
            "missing-policy",
            request,
            current_user,
        )

    assert exc.value.status_code == 404
    assert exc.value.detail == "Governance policy not found."
    audit.assert_not_called()


def test_update_policy_status_database_error(
    current_user, monkeypatch
):
    current_user["client"] = FakeClient([
        Exception("Database error"),
    ])

    audit = MagicMock()
    monkeypatch.setattr(main, "record_audit", audit)

    request = main.GovernancePolicyStatusRequest(
        is_active=True
    )

    with pytest.raises(HTTPException) as exc:
        main.update_governance_policy_status(
            "policy-123",
            request,
            current_user,
        )

    assert exc.value.status_code == 500
    assert exc.value.detail == (
        "Failed to update governance policy status."
    )
    audit.assert_not_called()


def test_update_policy_status_audit_error(
    current_user, monkeypatch
):
    policy = {
        "id": "policy-123",
        "is_active": True,
    }

    current_user["client"] = FakeClient([[policy]])

    audit = MagicMock(
        side_effect=Exception("Audit error")
    )
    monkeypatch.setattr(main, "record_audit", audit)

    request = main.GovernancePolicyStatusRequest(
        is_active=True
    )

    with pytest.raises(HTTPException) as exc:
        main.update_governance_policy_status(
            "policy-123",
            request,
            current_user,
        )

    assert exc.value.status_code == 500
    assert exc.value.detail == (
        "Failed to update governance policy status."
    )
    audit.assert_called_once()
