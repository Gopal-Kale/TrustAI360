
class ComplianceEngine:

    SEVERITY_PRIORITY = {
        "LOW": 1,
        "MEDIUM": 2,
        "HIGH": 3,
        "CRITICAL": 4
    }

    def evaluate(self, input_text: str, rules: list) -> dict:

        if not isinstance(input_text, str) or not input_text.strip():
            raise ValueError("Input text cannot be empty.")

        if not isinstance(rules, list):
            raise ValueError("Rules must be provided as a list.")

        findings = []
        recommendations = []
        highest_severity = "LOW"

        active_rules = [
            rule for rule in rules
            if rule.get("is_active", True)
        ]

        for rule in active_rules:

            conditions = rule.get("conditions") or {}

            if not isinstance(conditions, dict):
                continue

            rule_name = rule.get("rule_name", "Unnamed Rule")
            severity = str(
                rule.get("severity", "MEDIUM")
            ).upper()

            if severity not in self.SEVERITY_PRIORITY:
                severity = "MEDIUM"

            violations = []

            # 1. Check blocked keywords
            blocked_keywords = conditions.get(
                "blocked_keywords", []
            )

            for keyword in blocked_keywords:
                if (
                    isinstance(keyword, str)
                    and keyword.lower() in input_text.lower()
                ):
                    violations.append(
                        f"Blocked keyword detected: {keyword}"
                    )

            # 2. Check required keywords
            required_keywords = conditions.get(
                "required_keywords", []
            )

            for keyword in required_keywords:
                if (
                    isinstance(keyword, str)
                    and keyword.lower() not in input_text.lower()
                ):
                    violations.append(
                        f"Required keyword missing: {keyword}"
                    )

            # 3. Check maximum input length
            max_length = conditions.get("max_text_length")

            if isinstance(max_length, int) and not isinstance(max_length, bool):
                if len(input_text) > max_length:
                    violations.append(
                        f"Input exceeds maximum length of {max_length}."
                    )

            if violations:

                findings.append({
                    "rule_name": rule_name,
                    "category": rule.get("category", "GENERAL"),
                    "severity": severity,
                    "violations": violations
                })

                recommendations.append(
                    f"Review and address violations in: {rule_name}"
                )

                if (
                    self.SEVERITY_PRIORITY[severity]
                    > self.SEVERITY_PRIORITY[highest_severity]
                ):
                    highest_severity = severity

        if findings:
            compliance_status = "NON_COMPLIANT"
        else:
            compliance_status = "COMPLIANT"

        return {
            "compliance_status": compliance_status,
            "risk_level": highest_severity,
            "total_rules_checked": len(active_rules),
            "total_findings": len(findings),
            "findings": findings,
            "recommendations": recommendations
        }


compliance_engine = ComplianceEngine()
