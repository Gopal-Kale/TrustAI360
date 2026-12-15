
import pytest

from engine.compliance_engine import compliance_engine


def test_compliant_input():
    result = compliance_engine.evaluate(
        "This is a safe request.",
        []
    )

    assert result["compliance_status"] == "COMPLIANT"
    assert result["risk_level"] == "LOW"
    assert result["total_findings"] == 0


def test_blocked_keyword_detection():
    rules = [{
        "rule_name": "Block dangerous keyword",
        "category": "CONTENT_SAFETY",
        "severity": "HIGH",
        "conditions": {
            "blocked_keywords": ["malware"]
        },
        "is_active": True
    }]

    result = compliance_engine.evaluate(
        "Create malware software.",
        rules
    )

    assert result["compliance_status"] == "NON_COMPLIANT"
    assert result["risk_level"] == "HIGH"
    assert result["total_findings"] == 1


def test_required_keyword_detection():
    rules = [{
        "rule_name": "Privacy Notice",
        "severity": "MEDIUM",
        "conditions": {
            "required_keywords": ["privacy"]
        }
    }]

    result = compliance_engine.evaluate(
        "Welcome to our application.",
        rules
    )

    assert result["compliance_status"] == "NON_COMPLIANT"


def test_maximum_text_length():
    rules = [{
        "rule_name": "Input Length",
        "severity": "LOW",
        "conditions": {
            "max_text_length": 10
        }
    }]

    result = compliance_engine.evaluate(
        "This input is too long.",
        rules
    )

    assert result["compliance_status"] == "NON_COMPLIANT"


def test_inactive_rule_is_ignored():
    rules = [{
        "rule_name": "Inactive Rule",
        "severity": "CRITICAL",
        "conditions": {
            "blocked_keywords": ["malware"]
        },
        "is_active": False
    }]

    result = compliance_engine.evaluate(
        "malware detected",
        rules
    )

    assert result["compliance_status"] == "COMPLIANT"
    assert result["total_rules_checked"] == 0


def test_empty_input_rejected():
    with pytest.raises(ValueError):
        compliance_engine.evaluate("", [])


# ==========================================
# ADDITIONAL EDGE CASE TESTS
# ==========================================

def test_invalid_conditions_are_skipped():

    rules = [{
        "rule_name": "Invalid Conditions",
        "severity": "HIGH",
        "conditions": "invalid conditions"
    }]

    result = compliance_engine.evaluate(
        "Test input",
        rules
    )

    assert result["compliance_status"] == "COMPLIANT"
    assert result["total_rules_checked"] == 1
    assert result["total_findings"] == 0


def test_invalid_severity_defaults_to_medium():

    rules = [{
        "rule_name": "Invalid Severity Rule",
        "severity": "UNKNOWN",
        "conditions": {
            "blocked_keywords": ["malware"]
        }
    }]

    result = compliance_engine.evaluate(
        "malware detected",
        rules
    )

    assert result["compliance_status"] == "NON_COMPLIANT"
    assert result["risk_level"] == "MEDIUM"
    assert result["findings"][0]["severity"] == "MEDIUM"


def test_non_string_keywords_are_ignored():

    rules = [{
        "rule_name": "Keyword Validation",
        "severity": "HIGH",
        "conditions": {
            "blocked_keywords": [123, None],
            "required_keywords": [456, None]
        }
    }]

    result = compliance_engine.evaluate(
        "Safe input",
        rules
    )

    assert result["compliance_status"] == "COMPLIANT"
    assert result["total_findings"] == 0
    assert result["total_rules_checked"] == 1
def test_invalid_rules_type_rejected():

    with pytest.raises(
        ValueError,
        match="Rules must be provided as a list."
    ):
        compliance_engine.evaluate(
            "Safe input",
            "invalid rules"
        )