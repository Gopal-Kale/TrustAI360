
import pytest
from fastapi import HTTPException

import main


class FakeResponse:
    def __init__(self, data=None):
        self.data = data


class FakeQuery:
    def __init__(self, responses):
        self.responses = responses
        self.filters = []
        self.order_args = None

    def select(self, *args):
        return self

    def eq(self, *args):
        self.filters.append(("eq", args))
        return self

    def gte(self, *args):
        self.filters.append(("gte", args))
        return self

    def lte(self, *args):
        self.filters.append(("lte", args))
        return self

    def order(self, *args, **kwargs):
        self.order_args = (args, kwargs)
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
def evaluation_data():
    return [
        {
            "id": "eval-1",
            "compliance_status": "COMPLIANT",
            "risk_level": "LOW",
        },
        {
            "id": "eval-2",
            "compliance_status": "NON_COMPLIANT",
            "risk_level": "HIGH",
        },
    ]


# SUCCESS CASES

def test_filter_evaluations_without_filters(
    current_user, evaluation_data
):
    current_user["client"] = FakeClient([evaluation_data])

    result = main.filter_compliance_evaluations(
        current_user=current_user
    )

    assert result["status"] == "success"
    assert result["total_evaluations"] == 2
    assert result["evaluations"] == evaluation_data
    assert result["filters_applied"]["compliance_status"] is None


def test_filter_evaluations_by_status(
    current_user, evaluation_data
):
    current_user["client"] = FakeClient([evaluation_data])

    result = main.filter_compliance_evaluations(
        compliance_status="compliant",
        current_user=current_user,
    )

    assert result["status"] == "success"
    assert result["filters_applied"]["compliance_status"] == "COMPLIANT"


def test_filter_evaluations_by_risk_level(
    current_user, evaluation_data
):
    current_user["client"] = FakeClient([evaluation_data])

    result = main.filter_compliance_evaluations(
        risk_level="high",
        current_user=current_user,
    )

    assert result["status"] == "success"
    assert result["filters_applied"]["risk_level"] == "HIGH"


def test_filter_evaluations_by_date_range(
    current_user, evaluation_data
):
    current_user["client"] = FakeClient([evaluation_data])

    result = main.filter_compliance_evaluations(
        start_date="2026-01-01T00:00:00",
        end_date="2026-12-31T23:59:59",
        current_user=current_user,
    )

    assert result["status"] == "success"
    assert result["filters_applied"]["start_date"] == (
        "2026-01-01T00:00:00"
    )
    assert result["filters_applied"]["end_date"] == (
        "2026-12-31T23:59:59"
    )


def test_filter_evaluations_empty_response(current_user):
    current_user["client"] = FakeClient([[]])

    result = main.filter_compliance_evaluations(
        current_user=current_user
    )

    assert result["status"] == "success"
    assert result["total_evaluations"] == 0
    assert result["evaluations"] == []


# VALIDATION ERRORS

def test_filter_evaluations_invalid_status(current_user):
    with pytest.raises(HTTPException) as exc:
        main.filter_compliance_evaluations(
            compliance_status="INVALID",
            current_user=current_user,
        )

    assert exc.value.status_code == 400
    assert exc.value.detail == "Invalid compliance status."


def test_filter_evaluations_invalid_risk_level(current_user):
    with pytest.raises(HTTPException) as exc:
        main.filter_compliance_evaluations(
            risk_level="INVALID",
            current_user=current_user,
        )

    assert exc.value.status_code == 400
    assert exc.value.detail == "Invalid risk level."


def test_filter_evaluations_invalid_start_date(current_user):
    with pytest.raises(HTTPException) as exc:
        main.filter_compliance_evaluations(
            start_date="invalid-date",
            current_user=current_user,
        )

    assert exc.value.status_code == 400
    assert exc.value.detail == (
        "Invalid start_date format. Use ISO 8601."
    )


def test_filter_evaluations_invalid_end_date(current_user):
    with pytest.raises(HTTPException) as exc:
        main.filter_compliance_evaluations(
            end_date="invalid-date",
            current_user=current_user,
        )

    assert exc.value.status_code == 400
    assert exc.value.detail == (
        "Invalid end_date format. Use ISO 8601."
    )


# DATABASE ERROR

def test_filter_evaluations_database_error(current_user):
    current_user["client"] = FakeClient([
        Exception("Database error")
    ])

    with pytest.raises(HTTPException) as exc:
        main.filter_compliance_evaluations(
            current_user=current_user
        )

    assert exc.value.status_code == 500
    assert exc.value.detail == (
        "Failed to filter compliance evaluations."
    )
