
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

    def maybe_single(self):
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
def policy_data():
    return {
        "id": "policy-123",
        "policy_name": "Data Protection Policy",
        "description": "Protect user data",
        "policy_type": "SECURITY",
        "rules": {"encryption": True},
        "created_by": "test-user-123",
    }


@pytest.fixture
def create_request():
    return main.GovernancePolicyRequest(
        policy_name="Data Protection Policy",
        description="Protect user data",
        policy_type="SECURITY",
        rules={"encryption": True},
    )


# CREATE POLICY

def test_create_governance_policy_success(
    current_user, create_request, policy_data, monkeypatch
):
    current_user["client"] = FakeClient([[policy_data]])
    audit = MagicMock()
    monkeypatch.setattr(main, "record_audit", audit)

    result = main.create_governance_policy(
        create_request, current_user
    )

    assert result["status"] == "success"
    assert result["policy"] == policy_data
    audit.assert_called_once()


def test_create_governance_policy_empty_response(
    current_user, create_request
):
    current_user["client"] = FakeClient([[]])

    with pytest.raises(HTTPException) as exc:
        main.create_governance_policy(
            create_request, current_user
        )

    assert exc.value.status_code == 500
    assert exc.value.detail == "Governance policy could not be created."


def test_create_governance_policy_database_error(
    current_user, create_request
):
    current_user["client"] = FakeClient([
        Exception("Database error")
    ])

    with pytest.raises(HTTPException) as exc:
        main.create_governance_policy(
            create_request, current_user
        )

    assert exc.value.status_code == 500


# GET ALL POLICIES

def test_get_governance_policies_success(
    current_user, policy_data
):
    current_user["client"] = FakeClient([
        [policy_data]
    ])

    result = main.get_governance_policies(current_user)

    assert result["status"] == "success"
    assert result["total_policies"] == 1
    assert result["policies"] == [policy_data]


def test_get_governance_policies_empty(current_user):
    current_user["client"] = FakeClient([[]])

    result = main.get_governance_policies(current_user)

    assert result["status"] == "success"
    assert result["total_policies"] == 0
    assert result["policies"] == []


def test_get_governance_policies_database_error(current_user):
    current_user["client"] = FakeClient([
        Exception("Database error")
    ])

    with pytest.raises(HTTPException) as exc:
        main.get_governance_policies(current_user)

    assert exc.value.status_code == 500


# GET POLICY BY ID

def test_get_governance_policy_by_id_success(
    current_user, policy_data
):
    current_user["client"] = FakeClient([
        policy_data
    ])

    result = main.get_governance_policy_by_id(
        "policy-123", current_user
    )

    assert result["status"] == "success"
    assert result["policy"] == policy_data


def test_get_governance_policy_by_id_not_found(current_user):
    current_user["client"] = FakeClient([None])

    with pytest.raises(HTTPException) as exc:
        main.get_governance_policy_by_id(
            "missing-id", current_user
        )

    assert exc.value.status_code == 404


def test_get_governance_policy_by_id_database_error(
    current_user
):
    current_user["client"] = FakeClient([
        Exception("Database error")
    ])

    with pytest.raises(HTTPException) as exc:
        main.get_governance_policy_by_id(
            "policy-123", current_user
        )

    assert exc.value.status_code == 500


# UPDATE POLICY

def test_update_governance_policy_success(
    current_user, policy_data, monkeypatch
):
    current_user["client"] = FakeClient([
        [policy_data]
    ])
    audit = MagicMock()
    monkeypatch.setattr(main, "record_audit", audit)

    request = main.GovernancePolicyUpdateRequest(
        policy_name="Updated Policy"
    )

    result = main.update_governance_policy(
        "policy-123", request, current_user
    )

    assert result["status"] == "success"
    assert result["policy"] == policy_data
    audit.assert_called_once()


def test_update_governance_policy_empty_request(current_user):
    request = main.GovernancePolicyUpdateRequest()

    with pytest.raises(HTTPException) as exc:
        main.update_governance_policy(
            "policy-123", request, current_user
        )

    assert exc.value.status_code == 400


def test_update_governance_policy_not_found(current_user):
    current_user["client"] = FakeClient([[]])

    request = main.GovernancePolicyUpdateRequest(
        policy_name="Updated Policy"
    )

    with pytest.raises(HTTPException) as exc:
        main.update_governance_policy(
            "policy-123", request, current_user
        )

    assert exc.value.status_code == 404


def test_update_governance_policy_database_error(current_user):
    current_user["client"] = FakeClient([
        Exception("Database error")
    ])

    request = main.GovernancePolicyUpdateRequest(
        policy_name="Updated Policy"
    )

    with pytest.raises(HTTPException) as exc:
        main.update_governance_policy(
            "policy-123", request, current_user
        )

    assert exc.value.status_code == 500


# DELETE POLICY

def test_delete_governance_policy_success(
    current_user, monkeypatch
):
    current_user["client"] = FakeClient([
        [{"id": "policy-123", "policy_name": "Test Policy"}],
        [],
    ])
    audit = MagicMock()
    monkeypatch.setattr(main, "record_audit", audit)

    result = main.delete_governance_policy(
        "policy-123", current_user
    )

    assert result["status"] == "success"
    assert result["deleted_policy_id"] == "policy-123"
    audit.assert_called_once()


def test_delete_governance_policy_not_found(current_user):
    current_user["client"] = FakeClient([[]])

    with pytest.raises(HTTPException) as exc:
        main.delete_governance_policy(
            "missing-id", current_user
        )

    assert exc.value.status_code == 404


def test_delete_governance_policy_database_error(current_user):
    current_user["client"] = FakeClient([
        Exception("Database error")
    ])

    with pytest.raises(HTTPException) as exc:
        main.delete_governance_policy(
            "policy-123", current_user
        )

    assert exc.value.status_code == 500
