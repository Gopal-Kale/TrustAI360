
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

    def insert(self, data):
        self.insert_data = data
        return self

    def eq(self, *args):
        return self

    def order(self, *args, **kwargs):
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


@pytest.fixture
def evaluation_data():
    return {
        "id": "evaluation-123",
        "input_summary": "Test compliance input",
        "compliance_status": "COMPLIANT",
        "risk_level": "LOW",
        "findings": [],
        "recommendations": [],
        "evaluated_by": "test-user-123",
        "evaluated_at": "2026-12-11T10:00:00+00:00",
    }


@pytest.fixture
def sample_evaluations():
    return [
        {
            "id": "1",
            "compliance_status": "COMPLIANT",
            "risk_level": "LOW",
        },
        {
            "id": "2",
            "compliance_status": "NON_COMPLIANT",
            "risk_level": "HIGH",
        },
        {
            "id": "3",
            "compliance_status": "PENDING",
            "risk_level": "CRITICAL",
        },
        {
            "id": "4",
            "compliance_status": "COMPLIANT",
            "risk_level": "MEDIUM",
        },
    ]


# COMPLIANCE EVALUATION

def test_evaluate_compliance_success(
    current_user, evaluation_data, monkeypatch
):
    current_user["client"] = FakeClient([
        [],
        [evaluation_data],
    ])

    expected_result = {
        "compliance_status": "COMPLIANT",
        "risk_level": "LOW",
        "findings": [],
        "recommendations": [],
    }

    evaluate_mock = MagicMock(return_value=expected_result)
    audit_mock = MagicMock()

    monkeypatch.setattr(
        main.compliance_engine, "evaluate", evaluate_mock
    )
    monkeypatch.setattr(main, "record_audit", audit_mock)

    request = main.ComplianceEvaluationRequest(
        input_text="Test compliance input"
    )

    result = main.evaluate_compliance(request, current_user)

    assert result["status"] == "success"
    assert result["evaluation_id"] == "evaluation-123"
    assert result["result"] == expected_result
    evaluate_mock.assert_called_once()
    audit_mock.assert_called_once()


def test_evaluate_compliance_empty_save_response(
    current_user, monkeypatch
):
    current_user["client"] = FakeClient([
        [],
        [],
    ])

    monkeypatch.setattr(
        main.compliance_engine,
        "evaluate",
        MagicMock(return_value={
            "compliance_status": "COMPLIANT",
            "risk_level": "LOW",
            "findings": [],
            "recommendations": [],
        }),
    )

    request = main.ComplianceEvaluationRequest(
        input_text="Test input"
    )

    with pytest.raises(HTTPException) as exc:
        main.evaluate_compliance(request, current_user)

    assert exc.value.status_code == 500


def test_evaluate_compliance_value_error(
    current_user, monkeypatch
):
    current_user["client"] = FakeClient([[]])

    monkeypatch.setattr(
        main.compliance_engine,
        "evaluate",
        MagicMock(side_effect=ValueError("Invalid input")),
    )

    request = main.ComplianceEvaluationRequest(
        input_text="Test input"
    )

    with pytest.raises(HTTPException) as exc:
        main.evaluate_compliance(request, current_user)

    assert exc.value.status_code == 400
    assert exc.value.detail == "Invalid input"


def test_evaluate_compliance_database_error(current_user):
    current_user["client"] = FakeClient([
        Exception("Database error")
    ])

    request = main.ComplianceEvaluationRequest(
        input_text="Test input"
    )

    with pytest.raises(HTTPException) as exc:
        main.evaluate_compliance(request, current_user)

    assert exc.value.status_code == 500


# COMPLIANCE EVALUATION HISTORY

def test_get_compliance_evaluations_success(
    current_user, evaluation_data
):
    current_user["client"] = FakeClient([
        [evaluation_data]
    ])

    result = main.get_compliance_evaluations(current_user)

    assert result["status"] == "success"
    assert result["total_evaluations"] == 1
    assert result["evaluations"] == [evaluation_data]


def test_get_compliance_evaluations_empty(current_user):
    current_user["client"] = FakeClient([[]])

    result = main.get_compliance_evaluations(current_user)

    assert result["status"] == "success"
    assert result["total_evaluations"] == 0
    assert result["evaluations"] == []


def test_get_compliance_evaluations_database_error(current_user):
    current_user["client"] = FakeClient([
        Exception("Database error")
    ])

    with pytest.raises(HTTPException) as exc:
        main.get_compliance_evaluations(current_user)

    assert exc.value.status_code == 500


# COMPLIANCE REPORT

def test_get_compliance_report_success(
    current_user, sample_evaluations
):
    current_user["client"] = FakeClient([
        sample_evaluations
    ])

    result = main.get_compliance_report(current_user)
    report = result["report"]

    assert result["status"] == "success"
    assert report["total_evaluations"] == 4
    assert report["compliant"] == 2
    assert report["non_compliant"] == 1
    assert report["pending"] == 1
    assert report["compliance_percentage"] == 50.0

    assert report["risk_breakdown"] == {
        "LOW": 1,
        "MEDIUM": 1,
        "HIGH": 1,
        "CRITICAL": 1,
    }


def test_get_compliance_report_empty(current_user):
    current_user["client"] = FakeClient([[]])

    result = main.get_compliance_report(current_user)
    report = result["report"]

    assert report["total_evaluations"] == 0
    assert report["compliant"] == 0
    assert report["compliance_percentage"] == 0
    assert report["recent_evaluations"] == []


def test_get_compliance_report_unknown_risk(
    current_user
):
    current_user["client"] = FakeClient([[
        {
            "compliance_status": "COMPLIANT",
            "risk_level": "UNKNOWN",
        },
        {
            "compliance_status": "PENDING",
            "risk_level": None,
        },
    ]])

    result = main.get_compliance_report(current_user)
    report = result["report"]

    assert report["total_evaluations"] == 2
    assert report["risk_breakdown"]["LOW"] == 1
    assert sum(report["risk_breakdown"].values()) == 1


def test_get_compliance_report_database_error(current_user):
    current_user["client"] = FakeClient([
        Exception("Database error")
    ])

    with pytest.raises(HTTPException) as exc:
        main.get_compliance_report(current_user)

    assert exc.value.status_code == 500


# COMPLIANCE PDF EXPORT

def test_export_compliance_report_pdf_success(
    current_user, sample_evaluations, monkeypatch
):
    current_user["client"] = FakeClient([
        sample_evaluations
    ])

    pdf_mock = MagicMock(return_value=b"fake-pdf-content")
    monkeypatch.setattr(main, "generate_compliance_pdf", pdf_mock)

    result = main.export_compliance_report_pdf(current_user)

    assert result.status_code == 200
    assert result.media_type == "application/pdf"
    assert result.body == b"fake-pdf-content"
    assert "attachment" in result.headers["content-disposition"]

    pdf_mock.assert_called_once()


def test_export_compliance_report_pdf_empty(
    current_user, monkeypatch
):
    current_user["client"] = FakeClient([[]])

    pdf_mock = MagicMock(return_value=b"empty-report-pdf")
    monkeypatch.setattr(main, "generate_compliance_pdf", pdf_mock)

    result = main.export_compliance_report_pdf(current_user)

    assert result.status_code == 200
    assert result.body == b"empty-report-pdf"

    report_data = pdf_mock.call_args.args[0]
    assert report_data["total_evaluations"] == 0
    assert report_data["compliance_percentage"] == 0


def test_export_compliance_report_pdf_generation_error(
    current_user, monkeypatch
):
    current_user["client"] = FakeClient([[]])

    monkeypatch.setattr(
        main,
        "generate_compliance_pdf",
        MagicMock(side_effect=Exception("PDF error")),
    )

    with pytest.raises(HTTPException) as exc:
        main.export_compliance_report_pdf(current_user)

    assert exc.value.status_code == 500


def test_export_compliance_report_pdf_database_error(current_user):
    current_user["client"] = FakeClient([
        Exception("Database error")
    ])

    with pytest.raises(HTTPException) as exc:
        main.export_compliance_report_pdf(current_user)

    assert exc.value.status_code == 500
