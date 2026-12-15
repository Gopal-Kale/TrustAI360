# TrustAI 360 - Risk Scoring Configuration

RISK_WEIGHTS = {
    "prompt_injection": 40,
    "unsafe_request": 70,
    "sensitive_information": 30,
}

RISK_THRESHOLDS = {
    "low": 0,
    "medium": 30,
    "high": 70,
}

SEVERITY_THRESHOLDS = {
    "low": 0,
    "moderate": 30,
    "high": 50,
    "critical": 70,
}

MAX_RISK_SCORE = 100