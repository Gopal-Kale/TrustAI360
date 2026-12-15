
from engine.pdf_export import generate_compliance_pdf


def test_generate_compliance_pdf_success():
    report_data = {
        "generated_at": "2026-12-11",
        "total_evaluations": 10,
        "compliant": 7,
        "non_compliant": 2,
        "pending": 1,
        "compliance_percentage": 70,
        "risk_breakdown": {
            "LOW": 4,
            "MEDIUM": 3,
            "HIGH": 2,
            "CRITICAL": 1,
        },
        "recent_evaluations": [
            {
                "id": "evaluation-123456789",
                "compliance_status": "COMPLIANT",
                "risk_level": "LOW",
                "findings": [],
            }
        ],
    }

    pdf_bytes = generate_compliance_pdf(report_data)

    assert isinstance(pdf_bytes, bytes)
    assert pdf_bytes.startswith(b"%PDF")
    assert b"%%EOF" in pdf_bytes
    assert len(pdf_bytes) > 500


def test_generate_pdf_with_empty_data():
    pdf_bytes = generate_compliance_pdf({})

    assert isinstance(pdf_bytes, bytes)
    assert pdf_bytes.startswith(b"%PDF")
    assert b"%%EOF" in pdf_bytes


def test_generate_pdf_without_recent_evaluations():
    report_data = {
        "total_evaluations": 5,
        "compliant": 3,
        "non_compliant": 1,
        "pending": 1,
        "compliance_percentage": 60,
        "risk_breakdown": {
            "LOW": 2,
            "MEDIUM": 2,
        },
        "recent_evaluations": [],
    }

    pdf_bytes = generate_compliance_pdf(report_data)

    assert pdf_bytes.startswith(b"%PDF")
    assert b"%%EOF" in pdf_bytes


def test_generate_pdf_with_missing_optional_fields():
    report_data = {
        "recent_evaluations": [
            {
                "id": "test-123456789",
            }
        ]
    }

    pdf_bytes = generate_compliance_pdf(report_data)

    assert pdf_bytes.startswith(b"%PDF")
    assert len(pdf_bytes) > 500


def test_generate_pdf_risk_breakdown_defaults():
    pdf_bytes = generate_compliance_pdf({
        "risk_breakdown": {}
    })

    assert pdf_bytes.startswith(b"%PDF")
    assert b"%%EOF" in pdf_bytes
