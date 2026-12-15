
import asyncio
import csv
import io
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
        "client": FakeClient([])
    }


@pytest.fixture
def evaluation_data():
    return [
        {
            "id": "eval-1",
            "input_summary": "Normal input",
            "compliance_status": "COMPLIANT",
            "risk_level": "LOW",
            "findings": [{"issue": "None"}],
            "recommendations": ["Continue monitoring"],
            "evaluated_by": "user-123",
            "evaluated_at": "2026-12-13T10:00:00"
        },
        {
            "id": "eval-2",
            "input_summary": "Second input",
            "compliance_status": "NON_COMPLIANT",
            "risk_level": "HIGH",
            "findings": [],
            "recommendations": [],
            "evaluated_by": "user-456",
            "evaluated_at": "2026-12-12T10:00:00"
        }
    ]


async def read_streaming_response(response):
    chunks = []

    async for chunk in response.body_iterator:
        chunks.append(chunk)

    return b"".join(chunks)


def get_csv_rows(response):
    content = asyncio.run(read_streaming_response(response))
    decoded = content.decode("utf-8-sig")
    return list(csv.reader(io.StringIO(decoded)))


def test_safe_csv_value_none():
    assert main.safe_csv_value(None) == ""


def test_safe_csv_value_normal_text():
    assert main.safe_csv_value("Normal text") == "Normal text"


@pytest.mark.parametrize(
    "value",
    ["=SUM(A1:A2)", "+123", "-123", "@formula", "\tvalue", "\rvalue"]
)
def test_safe_csv_value_formula_injection(value):
    assert main.safe_csv_value(value) == "'" + value


def test_export_evaluations_success(current_user, evaluation_data):
    current_user["client"] = FakeClient([evaluation_data])

    response = main.export_compliance_evaluations(
        current_user=current_user
    )

    assert response.status_code == 200
    assert response.media_type == "text/csv; charset=utf-8"
    assert "compliance_evaluations.csv" in response.headers[
        "Content-Disposition"
    ]

    rows = get_csv_rows(response)

    assert rows[0] == [
        "Evaluation ID",
        "Input Summary",
        "Compliance Status",
        "Risk Level",
        "Total Findings",
        "Findings",
        "Recommendations",
        "Evaluated By",
        "Evaluated At"
    ]

    assert len(rows) == 3
    assert rows[1][0] == "eval-1"
    assert rows[1][4] == "1"
    assert rows[2][0] == "eval-2"


def test_export_evaluations_empty_response(current_user):
    current_user["client"] = FakeClient([[]])

    response = main.export_compliance_evaluations(
        current_user=current_user
    )

    rows = get_csv_rows(response)

    assert len(rows) == 1
    assert rows[0][0] == "Evaluation ID"


def test_export_evaluations_with_status_filter(
    current_user, evaluation_data
):
    client = FakeClient([evaluation_data])
    current_user["client"] = client

    response = main.export_compliance_evaluations(
        compliance_status="compliant",
        current_user=current_user
    )

    assert response.status_code == 200
    assert ("eq", ("compliance_status", "COMPLIANT")) in (
        client.queries[0].filters
    )

    get_csv_rows(response)


def test_export_evaluations_with_risk_filter(
    current_user, evaluation_data
):
    client = FakeClient([evaluation_data])
    current_user["client"] = client

    response = main.export_compliance_evaluations(
        risk_level="high",
        current_user=current_user
    )

    assert response.status_code == 200
    assert ("eq", ("risk_level", "HIGH")) in (
        client.queries[0].filters
    )

    get_csv_rows(response)


def test_export_evaluations_with_date_filters(
    current_user, evaluation_data
):
    client = FakeClient([evaluation_data])
    current_user["client"] = client

    response = main.export_compliance_evaluations(
        start_date="2026-01-01T00:00:00",
        end_date="2026-12-31T23:59:59",
        current_user=current_user
    )

    assert response.status_code == 200

    filters = client.queries[0].filters

    assert any(item[0] == "gte" for item in filters)
    assert any(item[0] == "lte" for item in filters)

    get_csv_rows(response)


def test_export_evaluations_invalid_status(current_user):
    with pytest.raises(HTTPException) as exc:
        main.export_compliance_evaluations(
            compliance_status="INVALID",
            current_user=current_user
        )

    assert exc.value.status_code == 400
    assert exc.value.detail == "Invalid compliance status."


def test_export_evaluations_invalid_risk_level(current_user):
    with pytest.raises(HTTPException) as exc:
        main.export_compliance_evaluations(
            risk_level="INVALID",
            current_user=current_user
        )

    assert exc.value.status_code == 400
    assert exc.value.detail == "Invalid risk level."


def test_export_evaluations_invalid_start_date(current_user):
    with pytest.raises(HTTPException) as exc:
        main.export_compliance_evaluations(
            start_date="invalid-date",
            current_user=current_user
        )

    assert exc.value.status_code == 400
    assert exc.value.detail == (
        "Invalid start_date format. Use ISO 8601."
    )


def test_export_evaluations_invalid_end_date(current_user):
    with pytest.raises(HTTPException) as exc:
        main.export_compliance_evaluations(
            end_date="invalid-date",
            current_user=current_user
        )

    assert exc.value.status_code == 400
    assert exc.value.detail == (
        "Invalid end_date format. Use ISO 8601."
    )


def test_export_evaluations_database_error(current_user):
    current_user["client"] = FakeClient([
        Exception("Database error")
    ])

    with pytest.raises(HTTPException) as exc:
        main.export_compliance_evaluations(
            current_user=current_user
        )

    assert exc.value.status_code == 500
    assert exc.value.detail == (
        "Failed to export compliance evaluations."
    )


def test_export_evaluations_formula_injection_protection(current_user):
    malicious_data = [
        {
            "id": "=CMD()",
            "input_summary": "+malicious",
            "compliance_status": "COMPLIANT",
            "risk_level": "LOW",
            "findings": [],
            "recommendations": [],
            "evaluated_by": "@attacker",
            "evaluated_at": "2026-12-13T10:00:00"
        }
    ]

    current_user["client"] = FakeClient([malicious_data])

    response = main.export_compliance_evaluations(
        current_user=current_user
    )

    rows = get_csv_rows(response)

    assert rows[1][0] == "'=CMD()"
    assert rows[1][1] == "'+malicious"
    assert rows[1][7] == "'@attacker"
