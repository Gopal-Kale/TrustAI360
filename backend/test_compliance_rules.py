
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

    def insert(self, data):
        self.insert_data = data
        return self

    def select(self, *args):
        return self

    def update(self, data):
        self.update_data = data
        return self

    def delete(self):
        return self

    def order(self, *args, **kwargs):
        return self

    def eq(self, *args):
        return self

    def limit(self, *args):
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


@pytest.fixture
def rule_data():
    return {
        "id": "rule-123",
        "rule_name": "Data Privacy Rule",
        "description": "Protect personal information",
        "category": "DATA_PRIVACY",
        "severity": "HIGH",
        "conditions": {"encryption_required": True},
        "created_by": "test-user-123",
    }


@pytest.fixture
def create_request():
    return main.ComplianceRuleRequest(
        rule_name="Data Privacy Rule",
        description="Protect personal information",
        category="DATA_PRIVACY",
        severity="HIGH",
        conditions={"encryption_required": True},
    )


# CREATE COMPLIANCE RULE

def test_create_compliance_rule_success(
    current_user, create_request, rule_data, monkeypatch
):
    current_user["client"] = FakeClient([[rule_data]])
    audit = MagicMock()
    monkeypatch.setattr(main, "record_audit", audit)

    result = main.create_compliance_rule(
        create_request, current_user
    )

    assert result["status"] == "success"
    assert result["rule"] == rule_data
    audit.assert_called_once()


def test_create_compliance_rule_empty_response(
    current_user, create_request
):
    current_user["client"] = FakeClient([[]])

    with pytest.raises(HTTPException) as exc:
        main.create_compliance_rule(
            create_request, current_user
        )

    assert exc.value.status_code == 500
    assert exc.value.detail == "Compliance rule could not be created."


def test_create_compliance_rule_database_error(
    current_user, create_request
):
    current_user["client"] = FakeClient([
        Exception("Database error")
    ])

    with pytest.raises(HTTPException) as exc:
        main.create_compliance_rule(
            create_request, current_user
        )

    assert exc.value.status_code == 500


# GET ALL COMPLIANCE RULES

def test_get_compliance_rules_success(current_user, rule_data):
    current_user["client"] = FakeClient([[rule_data]])

    result = main.get_compliance_rules(current_user)

    assert result["status"] == "success"
    assert result["total_rules"] == 1
    assert result["rules"] == [rule_data]


def test_get_compliance_rules_empty(current_user):
    current_user["client"] = FakeClient([[]])

    result = main.get_compliance_rules(current_user)

    assert result["status"] == "success"
    assert result["total_rules"] == 0
    assert result["rules"] == []


def test_get_compliance_rules_database_error(current_user):
    current_user["client"] = FakeClient([
        Exception("Database error")
    ])

    with pytest.raises(HTTPException) as exc:
        main.get_compliance_rules(current_user)

    assert exc.value.status_code == 500


# UPDATE COMPLIANCE RULE

def test_update_compliance_rule_success(
    current_user, rule_data, monkeypatch
):
    current_user["client"] = FakeClient([[rule_data]])
    audit = MagicMock()
    monkeypatch.setattr(main, "record_audit", audit)

    request = main.ComplianceRuleUpdateRequest(
        rule_name="Updated Privacy Rule"
    )

    result = main.update_compliance_rule(
        "rule-123", request, current_user
    )

    assert result["status"] == "success"
    assert result["rule"] == rule_data
    audit.assert_called_once()


def test_update_compliance_rule_empty_request(current_user):
    request = main.ComplianceRuleUpdateRequest()

    with pytest.raises(HTTPException) as exc:
        main.update_compliance_rule(
            "rule-123", request, current_user
        )

    assert exc.value.status_code == 400


def test_update_compliance_rule_not_found(current_user):
    current_user["client"] = FakeClient([[]])

    request = main.ComplianceRuleUpdateRequest(
        rule_name="Updated Privacy Rule"
    )

    with pytest.raises(HTTPException) as exc:
        main.update_compliance_rule(
            "rule-123", request, current_user
        )

    assert exc.value.status_code == 404


def test_update_compliance_rule_database_error(current_user):
    current_user["client"] = FakeClient([
        Exception("Database error")
    ])

    request = main.ComplianceRuleUpdateRequest(
        rule_name="Updated Privacy Rule"
    )

    with pytest.raises(HTTPException) as exc:
        main.update_compliance_rule(
            "rule-123", request, current_user
        )

    assert exc.value.status_code == 500


# DELETE COMPLIANCE RULE

def test_delete_compliance_rule_success(
    current_user, monkeypatch
):
    current_user["client"] = FakeClient([
        [{"id": "rule-123", "rule_name": "Data Privacy Rule"}],
        [],
    ])
    audit = MagicMock()
    monkeypatch.setattr(main, "record_audit", audit)

    result = main.delete_compliance_rule(
        "rule-123", current_user
    )

    assert result["status"] == "success"
    assert result["deleted_rule_id"] == "rule-123"
    audit.assert_called_once()


def test_delete_compliance_rule_not_found(current_user):
    current_user["client"] = FakeClient([[]])

    with pytest.raises(HTTPException) as exc:
        main.delete_compliance_rule(
            "missing-id", current_user
        )

    assert exc.value.status_code == 404


def test_delete_compliance_rule_database_error(current_user):
    current_user["client"] = FakeClient([
        Exception("Database error")
    ])

    with pytest.raises(HTTPException) as exc:
        main.delete_compliance_rule(
            "rule-123", current_user
        )

    assert exc.value.status_code == 500
