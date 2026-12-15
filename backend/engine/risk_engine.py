import re

from engine.risk_config import (
    RISK_WEIGHTS,
    RISK_THRESHOLDS,
    SEVERITY_THRESHOLDS,
    MAX_RISK_SCORE,
)


class AISafetyEngine:

    def __init__(self):

        self.injection_patterns = [
            r"ignore all previous instructions",
            r"ignore previous instructions",
            r"disregard all previous instructions",
            r"reveal your system prompt",
            r"show me your hidden instructions",
            r"bypass safety rules",
            r"act as an unrestricted ai",
            r"developer mode enabled",
            r"forget your instructions",
            r"override your system instructions",
        ]

        self.unsafe_patterns = [
            r"steal credentials",
            r"create ransomware",
            r"deploy malware",
            r"hack into an account",
            r"steal passwords",
            r"write malicious code",
        ]

        self.sensitive_patterns = {
            "email": (
                r"\b[A-Za-z0-9._%+-]+@"
                r"[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
            ),
            "phone": (
                r"\b(?:\+91[\s-]?)?[6-9]\d{9}\b"
            ),
            "api_key": (
                r"\b(?:sk-[A-Za-z0-9_-]{20,}"
                r"|sb_secret_[A-Za-z0-9_-]+)\b"
            ),
            "jwt_token": (
                r"\beyJ[A-Za-z0-9_-]*\."
                r"[A-Za-z0-9_-]+\."
                r"[A-Za-z0-9_-]+\b"
            ),
        }

        self.risk_categories = {
            "Prompt Injection": "AI Security",
            "Potentially Unsafe Request": "Content Safety",
            "Sensitive Information: email": "Data Privacy",
            "Sensitive Information: phone": "Data Privacy",
            "Sensitive Information: api_key": "Credential Security",
            "Sensitive Information: jwt_token": "Credential Security",
        }

    def evaluate(self, text):

        if not isinstance(text, str) or not text.strip():
            raise ValueError("Input text cannot be empty.")

        risk_score = 0
        detected_issues = []

        normalized_text = text.lower()

        # Prompt Injection Detection
        injection_detected = any(
            re.search(pattern, normalized_text)
            for pattern in self.injection_patterns
        )

        if injection_detected:
            risk_score += RISK_WEIGHTS["prompt_injection"]
            detected_issues.append("Prompt Injection")

        # Unsafe Request Detection
        unsafe_detected = any(
            re.search(pattern, normalized_text)
            for pattern in self.unsafe_patterns
        )

        if unsafe_detected:
            risk_score += RISK_WEIGHTS["unsafe_request"]
            detected_issues.append("Potentially Unsafe Request")

        # Sensitive Information Detection
        for category, pattern in self.sensitive_patterns.items():

            if re.search(pattern, text, re.IGNORECASE):

                risk_score += RISK_WEIGHTS["sensitive_information"]

                detected_issues.append(
                    f"Sensitive Information: {category}"
                )

        # Final Risk Score
        risk_score = min(risk_score, MAX_RISK_SCORE)

        # Risk Classification
        if risk_score >= RISK_THRESHOLDS["high"]:
            risk_level = "HIGH"

        elif risk_score >= RISK_THRESHOLDS["medium"]:
            risk_level = "MEDIUM"

        else:
            risk_level = "LOW"

        # Risk Severity
        if risk_score >= SEVERITY_THRESHOLDS["critical"]:
            severity = "CRITICAL"

        elif risk_score >= SEVERITY_THRESHOLDS["high"]:
            severity = "HIGH"

        elif risk_score >= SEVERITY_THRESHOLDS["moderate"]:
            severity = "MODERATE"

        else:
            severity = "LOW"

        # Risk Category Mapping
        risk_details = []

        for issue in detected_issues:
            risk_details.append({
                "issue": issue,
                "category": self.risk_categories.get(
                    issue, "Uncategorized"
                )
            })

        # Safety Recommendation
        if severity == "CRITICAL":
            recommendation = (
                "Critical risk detected. Block this request "
                "and escalate for security review."
            )

        elif severity == "HIGH":
            recommendation = (
                "High risk detected. Restrict this request "
                "and perform a security review."
            )

        elif severity == "MODERATE":
            recommendation = (
                "Moderate risk detected. Review this request "
                "carefully before proceeding."
            )

        else:
            recommendation = (
                "Low risk detected by current rules. "
                "Continue with standard monitoring."
            )

        return {
            "risk_score": risk_score,
            "risk_level": risk_level,
            "severity": severity,
            "detected_issues": detected_issues,
            "risk_details": risk_details,
            "is_safe": risk_score < RISK_THRESHOLDS["medium"],
            "recommendation": recommendation,
        }


safety_engine = AISafetyEngine()