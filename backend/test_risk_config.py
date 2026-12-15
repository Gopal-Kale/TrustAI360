from engine.risk_config import (
    RISK_WEIGHTS,
    RISK_THRESHOLDS,
    SEVERITY_THRESHOLDS,
    MAX_RISK_SCORE,
)


def test_risk_weights():
    assert RISK_WEIGHTS["prompt_injection"] == 40
    assert RISK_WEIGHTS["unsafe_request"] == 70
    assert RISK_WEIGHTS["sensitive_information"] == 30


def test_risk_thresholds():
    assert RISK_THRESHOLDS["medium"] == 30
    assert RISK_THRESHOLDS["high"] == 70


def test_severity_thresholds():
    assert SEVERITY_THRESHOLDS["moderate"] == 30
    assert SEVERITY_THRESHOLDS["high"] == 50
    assert SEVERITY_THRESHOLDS["critical"] == 70


def test_max_risk_score():
    assert MAX_RISK_SCORE == 100