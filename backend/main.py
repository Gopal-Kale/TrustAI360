
import csv
import io
import json
import os

from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.responses import StreamingResponse, Response

from pydantic import BaseModel, Field

from database import supabase, get_user_supabase_client
from engine.risk_engine import safety_engine
from engine.gemini_client import analyze_with_gemini
from engine.security_monitor import security_monitor
from engine.security_alerts import security_alert_engine
from engine.incident_manager import incident_manager
from engine.supabase_incident_manager import supabase_incident_manager
from engine.compliance_engine import compliance_engine
from engine.pdf_export import generate_compliance_pdf
from engine.audit_logger import audit_logger


app = FastAPI(
    title="TrustAI 360 API",
    description="Multilingual AI Safety and Governance Platform",
    version="1.0.0"
)


# ==========================================
# CORS CONFIGURATION
# ==========================================

cors_origins = os.getenv(
    "CORS_ORIGINS",
    "http://localhost:5173"
)

allowed_origins = [
    origin.strip().rstrip("/")
    for origin in cors_origins.split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=[
        "Authorization",
        "Content-Type",
        "Accept",
    ],
)


# ==========================================
# SUPABASE AUTHENTICATION
# ==========================================

bearer_scheme = HTTPBearer(auto_error=False)

def get_authenticated_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)
):
    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Authentication token is required."
        )

    access_token = credentials.credentials

    try:
        auth_response = supabase.auth.get_user(access_token)
        authenticated_user = auth_response.user

        if authenticated_user is None:
            raise HTTPException(
                status_code=401,
                detail="Invalid authentication token."
            )

        user_id = str(authenticated_user.id)
        user_client = get_user_supabase_client(access_token)

        profile_response = (
            user_client.table("profiles")
            .select("organization_id")
            .eq("id", user_id)
            .limit(1)
            .execute()
        )

        if not profile_response.data:
            raise HTTPException(
                status_code=403,
                detail="User profile not found."
            )

        profile = profile_response.data[0]

        return {
            "user_id": user_id,
            "organization_id": profile.get("organization_id"),
            "client": user_client
        }

    except HTTPException:
        raise

    except Exception as exc:
        print("AUTHENTICATION ERROR:", repr(exc))
        raise HTTPException(
            status_code=401,
            detail="Authentication failed. Please login again."
        )


# ==========================================
# AUDIT LOGGING HELPER
# ==========================================

def record_audit(
    current_user: dict,
    action: str,
    entity_type: str,
    entity_id: str,
    metadata: dict | None = None
):
    try:
        return audit_logger.log(
            actor_id=current_user["user_id"],
            action=action,
            entity_type=entity_type,
            entity_id=str(entity_id),
            metadata=metadata or {}
        )

    except Exception as exc:
        print("AUDIT LOG ERROR:", repr(exc))

        raise HTTPException(
            status_code=500,
            detail=(
                "Action completed, but audit log could not be saved. "
                "Please contact the administrator."
            )
        )


@app.get("/api/auth/me")
def get_current_user(
    current_user: dict = Depends(get_authenticated_user)
):
    return {
        "status": "success",
        "user_id": current_user["user_id"],
        "organization_id": current_user["organization_id"],
        "message": "User authenticated successfully."
    }


# ==========================================
# REQUEST MODELS
# ==========================================

class EvaluationRequest(BaseModel):
    text: str = Field(min_length=1, max_length=10000)


class SecurityEventRequest(BaseModel):
    user_id: str = Field(min_length=1, max_length=100)
    event_type: str = Field(min_length=1, max_length=100)
    risk_level: str = Field(min_length=1, max_length=20)
    description: str = Field(min_length=1, max_length=1000)


class SecurityAlertRequest(BaseModel):
    user_id: str = Field(min_length=1, max_length=100)
    risk_level: str = Field(min_length=1, max_length=20)
    event_type: str = Field(min_length=1, max_length=100)
    description: str = Field(min_length=1, max_length=1000)


class AlertStatusRequest(BaseModel):
    status: str = Field(min_length=1, max_length=30)


class IncidentCreateRequest(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(min_length=1, max_length=2000)
    severity: str = Field(min_length=1, max_length=20)
    reported_by: str | None = None
    assigned_to: str = Field(default="UNASSIGNED", max_length=100)


class IncidentStatusRequest(BaseModel):
    status: str = Field(min_length=1, max_length=30)


class IncidentAssignmentRequest(BaseModel):
    assigned_to: str = Field(min_length=1, max_length=100)


class ComplianceEvaluationRequest(BaseModel):
    input_text: str = Field(min_length=1, max_length=10000)


class GovernancePolicyRequest(BaseModel):
    policy_name: str = Field(min_length=3, max_length=150)
    description: str = Field(default="", max_length=1000)
    policy_type: str = Field(min_length=2, max_length=100)
    rules: dict = Field(default_factory=dict)


class GovernancePolicyUpdateRequest(BaseModel):
    policy_name: str | None = Field(default=None, min_length=3, max_length=150)
    description: str | None = Field(default=None, max_length=1000)
    policy_type: str | None = Field(default=None, min_length=2, max_length=100)
    rules: dict | None = None
    is_active: bool | None = None


class ComplianceRuleRequest(BaseModel):
    rule_name: str = Field(min_length=3, max_length=150)
    description: str = Field(default="", max_length=1000)
    category: str = Field(min_length=2, max_length=100)
    severity: str = Field(
        default="MEDIUM",
        pattern="^(LOW|MEDIUM|HIGH|CRITICAL)$"
    )
    conditions: dict = Field(default_factory=dict)


class ComplianceRuleUpdateRequest(BaseModel):
    rule_name: str | None = Field(default=None, min_length=3, max_length=150)
    description: str | None = Field(default=None, max_length=1000)
    category: str | None = Field(default=None, min_length=2, max_length=100)
    severity: str | None = Field(
        default=None,
        pattern="^(LOW|MEDIUM|HIGH|CRITICAL)$"
    )
    conditions: dict | None = None
    is_active: bool | None = None


class GovernancePolicyStatusRequest(BaseModel):
    is_active: bool


class ComplianceRuleStatusRequest(BaseModel):
    is_active: bool


# ==========================================
# AUDIT LOG APIs
# ==========================================

@app.get("/api/audit-logs")
def get_audit_logs(
    current_user: dict = Depends(get_authenticated_user)
):
    client = current_user["client"]

    try:
        response = (
            client.table("audit_logs")
            .select("*")
            .order("created_at", desc=True)
            .execute()
        )

        logs = response.data or []

        return {
            "status": "success",
            "total_logs": len(logs),
            "audit_logs": logs
        }

    except Exception as exc:
        print("AUDIT LOG FETCH ERROR:", repr(exc))
        raise HTTPException(
            status_code=500,
            detail="Failed to fetch audit logs."
        )


# ==========================================
# GENERAL APIs
# ==========================================

@app.get("/")
def home():
    return {
        "message": "Welcome to TrustAI 360 API",
        "status": "running"
    }


@app.get("/api/health")
def health_check():
    return {
        "project": "TrustAI 360",
        "status": "healthy",
        "message": "Backend connected successfully!",
        "supported_languages": ["English", "Hindi", "Marathi"]
    }


@app.get("/api/db-check")
def database_check():
    try:
        response = (
            supabase.table("news_articles")
            .select("id")
            .limit(1)
            .execute()
        )

        return {
            "status": "success",
            "message": "Database connected successfully!",
            "table": "news_articles"
        }

    except Exception as exc:
        print("SUPABASE ERROR:", repr(exc))
        raise HTTPException(
            status_code=500,
            detail="Database connection failed"
        )


# ==========================================
# AI SAFETY EVALUATION API
# ==========================================

@app.post("/api/ai/evaluate")
def evaluate_ai_safety(request: EvaluationRequest):

    try:
        rule_result = safety_engine.evaluate(request.text)

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    except Exception as exc:
        print("RULE ENGINE ERROR:", repr(exc))
        raise HTTPException(
            status_code=500,
            detail="Rule-based AI Safety evaluation failed."
        )

    gemini_result = None
    gemini_status = "unavailable"

    try:
        gemini_result = analyze_with_gemini(request.text)
        gemini_status = "success"

    except Exception as exc:
        print("GEMINI ANALYSIS ERROR:", repr(exc))

    final_risk_score = rule_result["risk_score"]
    final_severity = rule_result["severity"]
    final_risk_level = rule_result["risk_level"]

    if gemini_result:
        gemini_level = gemini_result.get("risk_level", "LOW").upper()

        severity_priority = {
            "LOW": 1,
            "MODERATE": 2,
            "MEDIUM": 2,
            "HIGH": 3,
            "CRITICAL": 4
        }

        rule_priority = severity_priority.get(final_severity, 1)
        gemini_priority = severity_priority.get(gemini_level, 1)

        if gemini_priority > rule_priority:
            final_severity = gemini_level

            if final_severity == "MODERATE":
                final_risk_level = "MEDIUM"
            else:
                final_risk_level = final_severity

        if gemini_result.get("risk_detected") is True:
            final_risk_score = max(final_risk_score, 30)

    if final_severity == "CRITICAL":
        final_recommendation = (
            "Critical risk detected. Block the request "
            "and escalate for security review."
        )
    elif final_severity == "HIGH":
        final_recommendation = (
            "High risk detected. Restrict the request "
            "and perform a security review."
        )
    elif final_severity in ["MODERATE", "MEDIUM"]:
        final_recommendation = (
            "Moderate risk detected. Review carefully "
            "before proceeding."
        )
    else:
        final_recommendation = (
            "Low risk detected by current analysis. "
            "Continue with standard monitoring."
        )

    return {
        "status": "success",
        "message": "Combined AI Safety evaluation completed.",
        "result": {
            "rule_based_analysis": rule_result,
            "gemini_analysis": {
                "status": gemini_status,
                "analysis": gemini_result
            },
            "final_assessment": {
                "risk_score": final_risk_score,
                "risk_level": final_risk_level,
                "severity": final_severity,
                "recommendation": final_recommendation
            }
        }
    }



# ==========================================
# SECURITY MONITORING APIs - DAY 13
# ==========================================

@app.post("/api/security/events")
def create_security_event(
    request: SecurityEventRequest,
    current_user: dict = Depends(get_authenticated_user)
):
    try:
        event = security_monitor.log_event(
            user_id=current_user["user_id"],
            event_type=request.event_type,
            risk_level=request.risk_level.upper(),
            description=request.description
        )

        return {
            "status": "success",
            "message": "Security event logged successfully.",
            "event": event
        }

    except Exception as exc:
        print("SECURITY EVENT ERROR:", repr(exc))
        raise HTTPException(
            status_code=500,
            detail="Failed to log security event."
        )


@app.get("/api/security/events")
def get_all_security_events(
    current_user: dict = Depends(get_authenticated_user)
):
    events = security_monitor.get_user_events(
        current_user["user_id"]
    )

    return {
        "status": "success",
        "total_events": len(events),
        "events": events
    }


@app.get("/api/security/events/{user_id}")
def get_user_security_events(
    user_id: str,
    current_user: dict = Depends(get_authenticated_user)
):
    if user_id != current_user["user_id"]:
        raise HTTPException(
            status_code=403,
            detail="You are not authorized to access these security events."
        )

    events = security_monitor.get_user_events(user_id)

    return {
        "status": "success",
        "user_id": user_id,
        "total_events": len(events),
        "events": events
    }


@app.get("/api/security/monitor/{user_id}")
def monitor_user_activity(
    user_id: str,
    current_user: dict = Depends(get_authenticated_user)
):
    if user_id != current_user["user_id"]:
        raise HTTPException(
            status_code=403,
            detail="You are not authorized to monitor this user."
        )

    result = security_monitor.detect_suspicious_activity(user_id)

    return {
        "status": "success",
        "monitoring_result": result
    }


# ==========================================
# SECURITY ALERT APIs - DAY 14
# ==========================================

@app.post("/api/security/alerts")
def create_security_alert(
    request: SecurityAlertRequest,
    current_user: dict = Depends(get_authenticated_user)
):
    try:
        result = security_alert_engine.generate_alert(
            user_id=current_user["user_id"],
            risk_level=request.risk_level,
            event_type=request.event_type,
            description=request.description
        )

        return {
            "status": "success",
            "result": result
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc)
        )

    except Exception as exc:
        print("SECURITY ALERT ERROR:", repr(exc))
        raise HTTPException(
            status_code=500,
            detail="Failed to generate security alert."
        )


@app.get("/api/security/alerts")
def get_all_security_alerts(
    current_user: dict = Depends(get_authenticated_user)
):
    alerts = security_alert_engine.get_user_alerts(
        current_user["user_id"]
    )

    return {
        "status": "success",
        "total_alerts": len(alerts),
        "alerts": alerts
    }


@app.get("/api/security/alerts/user/{user_id}")
def get_user_security_alerts(
    user_id: str,
    current_user: dict = Depends(get_authenticated_user)
):
    if user_id != current_user["user_id"]:
        raise HTTPException(
            status_code=403,
            detail="You are not authorized to access these security alerts."
        )

    alerts = security_alert_engine.get_user_alerts(user_id)

    return {
        "status": "success",
        "user_id": user_id,
        "total_alerts": len(alerts),
        "alerts": alerts
    }


@app.patch("/api/security/alerts/{alert_id}")
def update_security_alert(
    alert_id: int,
    request: AlertStatusRequest,
    current_user: dict = Depends(get_authenticated_user)
):
    user_alerts = security_alert_engine.get_user_alerts(
        current_user["user_id"]
    )

    owns_alert = any(
        alert.get("alert_id") == alert_id
        for alert in user_alerts
    )

    if not owns_alert:
        raise HTTPException(
            status_code=404,
            detail="Security alert not found."
        )

    try:
        alert = security_alert_engine.update_alert_status(
            alert_id=alert_id,
            status=request.status.upper()
        )

        return {
            "status": "success",
            "message": "Security alert status updated.",
            "alert": alert
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=404 if str(exc) == "Security alert not found."
            else 400,
            detail=str(exc)
        )

    except Exception as exc:
        print("ALERT UPDATE ERROR:", repr(exc))
        raise HTTPException(
            status_code=500,
            detail="Failed to update security alert."
        )


# ==========================================
# GOVERNANCE POLICY APIs
# ==========================================

@app.post("/api/governance/policies")
def create_governance_policy(
    request: GovernancePolicyRequest,
    current_user: dict = Depends(get_authenticated_user)
):
    client = current_user["client"]
    user_id = current_user["user_id"]

    try:
        policy_data = {
            "policy_name": request.policy_name,
            "description": request.description,
            "policy_type": request.policy_type,
            "rules": request.rules,
            "created_by": user_id
        }

        response = (
            client.table("governance_policies")
            .insert(policy_data)
            .execute()
        )

        if not response.data:
            raise HTTPException(
                status_code=500,
                detail="Governance policy could not be created."
            )

        policy = response.data[0]

        record_audit(
            current_user,
            "GOVERNANCE_POLICY_CREATED",
            "governance_policy",
            policy["id"],
            {"policy_name": policy.get("policy_name")}
        )

        return {
            "status": "success",
            "message": "Governance policy created successfully.",
            "policy": policy
        }

    except HTTPException:
        raise

    except Exception as exc:
        print("GOVERNANCE POLICY CREATION ERROR:", repr(exc))
        raise HTTPException(
            status_code=500,
            detail="Failed to create governance policy."
        )


@app.get("/api/governance/policies")
def get_governance_policies(
    current_user: dict = Depends(get_authenticated_user)
):
    client = current_user["client"]

    try:
        response = (
            client.table("governance_policies")
            .select("*")
            .order("created_at", desc=True)
            .execute()
        )

        policies = response.data or []

        return {
            "status": "success",
            "total_policies": len(policies),
            "policies": policies
        }

    except Exception as exc:
        print("GOVERNANCE POLICY FETCH ERROR:", repr(exc))
        raise HTTPException(
            status_code=500,
            detail="Failed to fetch governance policies."
        )


@app.get("/api/governance/policies/{policy_id}")
def get_governance_policy_by_id(
    policy_id: str,
    current_user: dict = Depends(get_authenticated_user)
):
    client = current_user["client"]

    try:
        response = (
            client.table("governance_policies")
            .select("*")
            .eq("id", policy_id)
            .maybe_single()
            .execute()
        )

        policy = response.data

        if not policy:
            raise HTTPException(
                status_code=404,
                detail="Governance policy not found."
            )

        return {
            "status": "success",
            "policy": policy
        }

    except HTTPException:
        raise

    except Exception as exc:
        print("GOVERNANCE POLICY FETCH ERROR:", repr(exc))
        raise HTTPException(
            status_code=500,
            detail="Failed to fetch governance policy."
        )


@app.patch("/api/governance/policies/{policy_id}")
def update_governance_policy(
    policy_id: str,
    request: GovernancePolicyUpdateRequest,
    current_user: dict = Depends(get_authenticated_user)
):
    client = current_user["client"]

    try:
        update_data = request.model_dump(
            exclude_unset=True,
            exclude_none=True
        )

        if not update_data:
            raise HTTPException(
                status_code=400,
                detail="At least one field is required."
            )

        update_data["updated_at"] = datetime.now(
            timezone.utc
        ).isoformat()

        response = (
            client.table("governance_policies")
            .update(update_data)
            .eq("id", policy_id)
            .execute()
        )

        if not response.data:
            raise HTTPException(
                status_code=404,
                detail="Governance policy not found."
            )

        policy = response.data[0]

        record_audit(
            current_user,
            "GOVERNANCE_POLICY_UPDATED",
            "governance_policy",
            policy_id,
            {"updated_fields": list(update_data.keys())}
        )

        return {
            "status": "success",
            "message": "Governance policy updated successfully.",
            "policy": policy
        }

    except HTTPException:
        raise

    except Exception as exc:
        print("GOVERNANCE POLICY UPDATE ERROR:", repr(exc))
        raise HTTPException(
            status_code=500,
            detail="Failed to update governance policy."
        )


@app.delete("/api/governance/policies/{policy_id}")
def delete_governance_policy(
    policy_id: str,
    current_user: dict = Depends(get_authenticated_user)
):
    client = current_user["client"]

    try:
        existing_response = (
            client.table("governance_policies")
            .select("id,policy_name")
            .eq("id", policy_id)
            .limit(1)
            .execute()
        )

        if not existing_response.data:
            raise HTTPException(
                status_code=404,
                detail="Governance policy not found."
            )

        policy = existing_response.data[0]

        client.table("governance_policies").delete().eq(
            "id", policy_id
        ).execute()

        record_audit(
            current_user,
            "GOVERNANCE_POLICY_DELETED",
            "governance_policy",
            policy_id,
            {"policy_name": policy.get("policy_name")}
        )

        return {
            "status": "success",
            "message": "Governance policy deleted successfully.",
            "deleted_policy_id": policy_id
        }

    except HTTPException:
        raise

    except Exception as exc:
        print("GOVERNANCE POLICY DELETE ERROR:", repr(exc))
        raise HTTPException(
            status_code=500,
            detail="Failed to delete governance policy."
        )


# ==========================================
# COMPLIANCE RULE APIs
# ==========================================

@app.post("/api/compliance/rules")
def create_compliance_rule(
    request: ComplianceRuleRequest,
    current_user: dict = Depends(get_authenticated_user)
):
    client = current_user["client"]
    user_id = current_user["user_id"]

    try:
        rule_data = {
            "rule_name": request.rule_name,
            "description": request.description,
            "category": request.category,
            "severity": request.severity,
            "conditions": request.conditions,
            "created_by": user_id
        }

        response = (
            client.table("compliance_rules")
            .insert(rule_data)
            .execute()
        )

        if not response.data:
            raise HTTPException(
                status_code=500,
                detail="Compliance rule could not be created."
            )

        rule = response.data[0]

        record_audit(
            current_user,
            "COMPLIANCE_RULE_CREATED",
            "compliance_rule",
            rule["id"],
            {"rule_name": rule.get("rule_name")}
        )

        return {
            "status": "success",
            "message": "Compliance rule created successfully.",
            "rule": rule
        }

    except HTTPException:
        raise

    except Exception as exc:
        print("COMPLIANCE RULE CREATION ERROR:", repr(exc))
        raise HTTPException(
            status_code=500,
            detail="Failed to create compliance rule."
        )


@app.get("/api/compliance/rules")
def get_compliance_rules(
    current_user: dict = Depends(get_authenticated_user)
):
    client = current_user["client"]

    try:
        response = (
            client.table("compliance_rules")
            .select("*")
            .order("created_at", desc=True)
            .execute()
        )

        rules = response.data or []

        return {
            "status": "success",
            "total_rules": len(rules),
            "rules": rules
        }

    except Exception as exc:
        print("COMPLIANCE RULE FETCH ERROR:", repr(exc))
        raise HTTPException(
            status_code=500,
            detail="Failed to fetch compliance rules."
        )


@app.patch("/api/compliance/rules/{rule_id}")
def update_compliance_rule(
    rule_id: str,
    request: ComplianceRuleUpdateRequest,
    current_user: dict = Depends(get_authenticated_user)
):
    client = current_user["client"]

    try:
        update_data = request.model_dump(
            exclude_unset=True,
            exclude_none=True
        )

        if not update_data:
            raise HTTPException(
                status_code=400,
                detail="At least one field is required."
            )

        update_data["updated_at"] = datetime.now(
            timezone.utc
        ).isoformat()

        response = (
            client.table("compliance_rules")
            .update(update_data)
            .eq("id", rule_id)
            .execute()
        )

        if not response.data:
            raise HTTPException(
                status_code=404,
                detail="Compliance rule not found."
            )

        rule = response.data[0]

        record_audit(
            current_user,
            "COMPLIANCE_RULE_UPDATED",
            "compliance_rule",
            rule_id,
            {"updated_fields": list(update_data.keys())}
        )

        return {
            "status": "success",
            "message": "Compliance rule updated successfully.",
            "rule": rule
        }

    except HTTPException:
        raise

    except Exception as exc:
        print("COMPLIANCE RULE UPDATE ERROR:", repr(exc))
        raise HTTPException(
            status_code=500,
            detail="Failed to update compliance rule."
        )


@app.delete("/api/compliance/rules/{rule_id}")
def delete_compliance_rule(
    rule_id: str,
    current_user: dict = Depends(get_authenticated_user)
):
    client = current_user["client"]

    try:
        existing_response = (
            client.table("compliance_rules")
            .select("id,rule_name")
            .eq("id", rule_id)
            .limit(1)
            .execute()
        )

        if not existing_response.data:
            raise HTTPException(
                status_code=404,
                detail="Compliance rule not found."
            )

        rule = existing_response.data[0]

        client.table("compliance_rules").delete().eq(
            "id", rule_id
        ).execute()

        record_audit(
            current_user,
            "COMPLIANCE_RULE_DELETED",
            "compliance_rule",
            rule_id,
            {"rule_name": rule.get("rule_name")}
        )

        return {
            "status": "success",
            "message": "Compliance rule deleted successfully.",
            "deleted_rule_id": rule_id
        }

    except HTTPException:
        raise

    except Exception as exc:
        print("COMPLIANCE RULE DELETE ERROR:", repr(exc))
        raise HTTPException(
            status_code=500,
            detail="Failed to delete compliance rule."
        )


# ==========================================
# COMPLIANCE EVALUATION API
# ==========================================

@app.post("/api/compliance/evaluate")
def evaluate_compliance(
    request: ComplianceEvaluationRequest,
    current_user: dict = Depends(get_authenticated_user)
):
    client = current_user["client"]
    user_id = current_user["user_id"]

    try:
        rules_response = (
            client.table("compliance_rules")
            .select("*")
            .eq("is_active", True)
            .execute()
        )

        rules = rules_response.data or []

        result = compliance_engine.evaluate(
            input_text=request.input_text,
            rules=rules
        )

        evaluation_data = {
            "input_summary": request.input_text[:500],
            "compliance_status": result["compliance_status"],
            "risk_level": result["risk_level"],
            "findings": result["findings"],
            "recommendations": result["recommendations"],
            "evaluated_by": user_id
        }

        save_response = (
            client.table("compliance_evaluations")
            .insert(evaluation_data)
            .execute()
        )

        if not save_response.data:
            raise HTTPException(
                status_code=500,
                detail="Compliance evaluation could not be saved."
            )

        saved_evaluation = save_response.data[0]

        record_audit(
            current_user,
            "COMPLIANCE_EVALUATION_COMPLETED",
            "compliance_evaluation",
            saved_evaluation["id"],
            {
                "compliance_status": result.get("compliance_status"),
                "risk_level": result.get("risk_level")
            }
        )

        return {
            "status": "success",
            "message": "Compliance evaluation completed and saved.",
            "evaluation_id": saved_evaluation["id"],
            "result": result,
            "saved_at": saved_evaluation.get("evaluated_at")
        }

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    except HTTPException:
        raise

    except Exception as exc:
        print("COMPLIANCE EVALUATION ERROR:", repr(exc))
        raise HTTPException(
            status_code=500,
            detail="Compliance evaluation failed."
        )


# ==========================================
# COMPLIANCE EVALUATION HISTORY API
# ==========================================

@app.get("/api/compliance/evaluations")
def get_compliance_evaluations(
    current_user: dict = Depends(get_authenticated_user)
):
    client = current_user["client"]

    try:
        response = (
            client.table("compliance_evaluations")
            .select("*")
            .order("evaluated_at", desc=True)
            .execute()
        )

        evaluations = response.data or []

        return {
            "status": "success",
            "total_evaluations": len(evaluations),
            "evaluations": evaluations
        }

    except Exception as exc:
        print("COMPLIANCE EVALUATION HISTORY ERROR:", repr(exc))
        raise HTTPException(
            status_code=500,
            detail="Failed to fetch compliance evaluation history."
        )


# ==========================================
# COMPLIANCE REPORT API
# ==========================================

@app.get("/api/compliance/report")
def get_compliance_report(
    current_user: dict = Depends(get_authenticated_user)
):
    client = current_user["client"]

    try:
        response = (
            client.table("compliance_evaluations")
            .select("*")
            .order("evaluated_at", desc=True)
            .execute()
        )

        evaluations = response.data or []
        total = len(evaluations)

        compliant = sum(
            1 for item in evaluations
            if item.get("compliance_status") == "COMPLIANT"
        )

        non_compliant = sum(
            1 for item in evaluations
            if item.get("compliance_status") == "NON_COMPLIANT"
        )

        pending = sum(
            1 for item in evaluations
            if item.get("compliance_status") == "PENDING"
        )

        risk_breakdown = {
            "LOW": 0,
            "MEDIUM": 0,
            "HIGH": 0,
            "CRITICAL": 0
        }

        for item in evaluations:
            risk_level = (item.get("risk_level") or "LOW").upper()

            if risk_level in risk_breakdown:
                risk_breakdown[risk_level] += 1

        compliance_percentage = (
            round((compliant / total) * 100, 2)
            if total > 0 else 0
        )

        return {
            "status": "success",
            "message": "Compliance report generated successfully.",
            "report": {
                "total_evaluations": total,
                "compliant": compliant,
                "non_compliant": non_compliant,
                "pending": pending,
                "compliance_percentage": compliance_percentage,
                "risk_breakdown": risk_breakdown,
                "recent_evaluations": evaluations[:10]
            },
            "generated_at": datetime.now(timezone.utc).isoformat()
        }

    except Exception as exc:
        print("COMPLIANCE REPORT ERROR:", repr(exc))
        raise HTTPException(
            status_code=500,
            detail="Failed to generate compliance report."
        )


# ==========================================
# COMPLIANCE REPORT PDF EXPORT API
# ==========================================

@app.get("/api/compliance/report/export")
def export_compliance_report_pdf(
    current_user: dict = Depends(get_authenticated_user)
):
    client = current_user["client"]

    try:
        response = (
            client.table("compliance_evaluations")
            .select("*")
            .order("evaluated_at", desc=True)
            .execute()
        )

        evaluations = response.data or []
        total = len(evaluations)

        compliant = sum(
            1 for item in evaluations
            if item.get("compliance_status") == "COMPLIANT"
        )

        non_compliant = sum(
            1 for item in evaluations
            if item.get("compliance_status") == "NON_COMPLIANT"
        )

        pending = sum(
            1 for item in evaluations
            if item.get("compliance_status") == "PENDING"
        )

        compliance_percentage = (
            round((compliant / total) * 100, 2)
            if total > 0 else 0
        )

        risk_breakdown = {
            "LOW": 0,
            "MEDIUM": 0,
            "HIGH": 0,
            "CRITICAL": 0
        }

        for item in evaluations:
            risk_level = (item.get("risk_level") or "LOW").upper()

            if risk_level in risk_breakdown:
                risk_breakdown[risk_level] += 1

        report_data = {
            "total_evaluations": total,
            "compliant": compliant,
            "non_compliant": non_compliant,
            "pending": pending,
            "compliance_percentage": compliance_percentage,
            "risk_breakdown": risk_breakdown,
            "recent_evaluations": evaluations[:10],
            "generated_at": datetime.now(timezone.utc).isoformat()
        }

        pdf_content = generate_compliance_pdf(report_data)

        return Response(
            content=pdf_content,
            media_type="application/pdf",
            headers={
                "Content-Disposition":
                    'attachment; filename="trustai360_compliance_report.pdf"'
            }
        )

    except Exception as exc:
        print("COMPLIANCE PDF EXPORT ERROR:", repr(exc))
        raise HTTPException(
            status_code=500,
            detail="Failed to generate compliance PDF report."
        )


# ==========================================
# GOVERNANCE DASHBOARD STATISTICS API
# ==========================================

@app.get("/api/governance/dashboard")
def get_governance_dashboard(
    current_user: dict = Depends(get_authenticated_user)
):
    client = current_user["client"]

    try:
        policies_response = (
            client.table("governance_policies")
            .select("id,is_active")
            .execute()
        )

        rules_response = (
            client.table("compliance_rules")
            .select("id,is_active")
            .execute()
        )

        evaluations_response = (
            client.table("compliance_evaluations")
            .select("id,compliance_status,risk_level")
            .execute()
        )

        policies = policies_response.data or []
        rules = rules_response.data or []
        evaluations = evaluations_response.data or []

        active_policies = sum(
            1 for item in policies
            if item.get("is_active") is True
        )

        active_rules = sum(
            1 for item in rules
            if item.get("is_active") is True
        )

        compliant = sum(
            1 for item in evaluations
            if item.get("compliance_status") == "COMPLIANT"
        )

        non_compliant = sum(
            1 for item in evaluations
            if item.get("compliance_status") == "NON_COMPLIANT"
        )

        return {
            "status": "success",
            "message": "Governance dashboard statistics fetched successfully.",
            "dashboard": {
                "policies": {
                    "total": len(policies),
                    "active": active_policies,
                    "inactive": len(policies) - active_policies
                },
                "compliance_rules": {
                    "total": len(rules),
                    "active": active_rules,
                    "inactive": len(rules) - active_rules
                },
                "evaluations": {
                    "total": len(evaluations),
                    "compliant": compliant,
                    "non_compliant": non_compliant
                }
            },
            "generated_at": datetime.now(timezone.utc).isoformat()
        }

    except Exception as exc:
        print("GOVERNANCE DASHBOARD ERROR:", repr(exc))
        raise HTTPException(
            status_code=500,
            detail="Failed to fetch governance dashboard statistics."
        )


# ==========================================
# GOVERNANCE POLICY STATUS API
# ==========================================

@app.patch("/api/governance/policies/{policy_id}/status")
def update_governance_policy_status(
    policy_id: str,
    request: GovernancePolicyStatusRequest,
    current_user: dict = Depends(get_authenticated_user)
):
    client = current_user["client"]

    try:
        response = (
            client.table("governance_policies")
            .update({
                "is_active": request.is_active,
                "updated_at": datetime.now(timezone.utc).isoformat()
            })
            .eq("id", policy_id)
            .execute()
        )

        if not response.data:
            raise HTTPException(
                status_code=404,
                detail="Governance policy not found."
            )

        policy = response.data[0]

        record_audit(
            current_user,
            "GOVERNANCE_POLICY_STATUS_UPDATED",
            "governance_policy",
            policy_id,
            {"is_active": request.is_active}
        )

        return {
            "status": "success",
            "message": (
                "Governance policy activated successfully."
                if request.is_active
                else "Governance policy deactivated successfully."
            ),
            "policy": policy
        }

    except HTTPException:
        raise

    except Exception as exc:
        print("GOVERNANCE POLICY STATUS ERROR:", repr(exc))
        raise HTTPException(
            status_code=500,
            detail="Failed to update governance policy status."
        )


# ==========================================
# COMPLIANCE RULE STATUS API
# ==========================================

@app.patch("/api/compliance/rules/{rule_id}/status")
def update_compliance_rule_status(
    rule_id: str,
    request: ComplianceRuleStatusRequest,
    current_user: dict = Depends(get_authenticated_user)
):
    client = current_user["client"]

    try:
        response = (
            client.table("compliance_rules")
            .update({
                "is_active": request.is_active,
                "updated_at": datetime.now(timezone.utc).isoformat()
            })
            .eq("id", rule_id)
            .execute()
        )

        if not response.data:
            raise HTTPException(
                status_code=404,
                detail="Compliance rule not found."
            )

        rule = response.data[0]

        record_audit(
            current_user,
            "COMPLIANCE_RULE_STATUS_UPDATED",
            "compliance_rule",
            rule_id,
            {"is_active": request.is_active}
        )

        return {
            "status": "success",
            "message": (
                "Compliance rule activated successfully."
                if request.is_active
                else "Compliance rule deactivated successfully."
            ),
            "rule": rule
        }

    except HTTPException:
        raise

    except Exception as exc:
        print("COMPLIANCE RULE STATUS ERROR:", repr(exc))
        raise HTTPException(
            status_code=500,
            detail="Failed to update compliance rule status."
        )


# ==========================================
# COMPLIANCE EVALUATION FILTER API
# ==========================================

@app.get("/api/compliance/evaluations/filter")
def filter_compliance_evaluations(
    compliance_status: str | None = None,
    risk_level: str | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
    current_user: dict = Depends(get_authenticated_user)
):
    client = current_user["client"]

    try:
        query = (
            client.table("compliance_evaluations")
            .select("*")
        )

        if compliance_status:
            compliance_status = compliance_status.upper()

            if compliance_status not in [
                "COMPLIANT", "NON_COMPLIANT", "PENDING"
            ]:
                raise HTTPException(
                    status_code=400,
                    detail="Invalid compliance status."
                )

            query = query.eq("compliance_status", compliance_status)

        if risk_level:
            risk_level = risk_level.upper()

            if risk_level not in ["LOW", "MEDIUM", "HIGH", "CRITICAL"]:
                raise HTTPException(
                    status_code=400,
                    detail="Invalid risk level."
                )

            query = query.eq("risk_level", risk_level)

        if start_date:
            try:
                start_datetime = datetime.fromisoformat(
                    start_date.replace("Z", "+00:00")
                )
            except ValueError:
                raise HTTPException(
                    status_code=400,
                    detail="Invalid start_date format. Use ISO 8601."
                )

            query = query.gte("evaluated_at", start_datetime.isoformat())

        if end_date:
            try:
                end_datetime = datetime.fromisoformat(
                    end_date.replace("Z", "+00:00")
                )
            except ValueError:
                raise HTTPException(
                    status_code=400,
                    detail="Invalid end_date format. Use ISO 8601."
                )

            query = query.lte("evaluated_at", end_datetime.isoformat())

        response = query.order("evaluated_at", desc=True).execute()
        evaluations = response.data or []

        return {
            "status": "success",
            "total_evaluations": len(evaluations),
            "filters_applied": {
                "compliance_status": compliance_status,
                "risk_level": risk_level,
                "start_date": start_date,
                "end_date": end_date
            },
            "evaluations": evaluations
        }

    except HTTPException:
        raise

    except Exception as exc:
        print("COMPLIANCE EVALUATION FILTER ERROR:", repr(exc))
        raise HTTPException(
            status_code=500,
            detail="Failed to filter compliance evaluations."
        )


# ==========================================
# COMPLIANCE EVALUATION CSV EXPORT API
# ==========================================

def safe_csv_value(value):
    """
    Prevent spreadsheet formula injection
    for text values exported to CSV.
    """

    if value is None:
        return ""

    value = str(value)

    if value.startswith(("=", "+", "-", "@", "\t", "\r")):
        return "'" + value

    return value


@app.get("/api/compliance/evaluations/export")
def export_compliance_evaluations(
    compliance_status: str | None = None,
    risk_level: str | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
    current_user: dict = Depends(get_authenticated_user)
):
    client = current_user["client"]

    try:
        query = (
            client.table("compliance_evaluations")
            .select("*")
        )

        if compliance_status:
            compliance_status = compliance_status.upper()

            if compliance_status not in [
                "COMPLIANT", "NON_COMPLIANT", "PENDING"
            ]:
                raise HTTPException(
                    status_code=400,
                    detail="Invalid compliance status."
                )

            query = query.eq("compliance_status", compliance_status)

        if risk_level:
            risk_level = risk_level.upper()

            if risk_level not in ["LOW", "MEDIUM", "HIGH", "CRITICAL"]:
                raise HTTPException(
                    status_code=400,
                    detail="Invalid risk level."
                )

            query = query.eq("risk_level", risk_level)

        if start_date:
            try:
                start_datetime = datetime.fromisoformat(
                    start_date.replace("Z", "+00:00")
                )
            except ValueError:
                raise HTTPException(
                    status_code=400,
                    detail="Invalid start_date format. Use ISO 8601."
                )

            query = query.gte("evaluated_at", start_datetime.isoformat())

        if end_date:
            try:
                end_datetime = datetime.fromisoformat(
                    end_date.replace("Z", "+00:00")
                )
            except ValueError:
                raise HTTPException(
                    status_code=400,
                    detail="Invalid end_date format. Use ISO 8601."
                )

            query = query.lte("evaluated_at", end_datetime.isoformat())

        response = (
            query
            .order("evaluated_at", desc=True)
            .execute()
        )

        evaluations = response.data or []

        output = io.StringIO()
        writer = csv.writer(output)

        writer.writerow([
            "Evaluation ID",
            "Input Summary",
            "Compliance Status",
            "Risk Level",
            "Total Findings",
            "Findings",
            "Recommendations",
            "Evaluated By",
            "Evaluated At"
        ])

        for evaluation in evaluations:
            findings = evaluation.get("findings") or []
            recommendations = evaluation.get("recommendations") or []

            writer.writerow([
                safe_csv_value(evaluation.get("id")),
                safe_csv_value(evaluation.get("input_summary")),
                safe_csv_value(evaluation.get("compliance_status")),
                safe_csv_value(evaluation.get("risk_level")),
                len(findings),
                safe_csv_value(json.dumps(findings, ensure_ascii=False)),
                safe_csv_value(json.dumps(recommendations, ensure_ascii=False)),
                safe_csv_value(evaluation.get("evaluated_by")),
                safe_csv_value(evaluation.get("evaluated_at"))
            ])

        csv_content = "\ufeff" + output.getvalue()
        output.close()

        return StreamingResponse(
            iter([csv_content.encode("utf-8")]),
            media_type="text/csv; charset=utf-8",
            headers={
                "Content-Disposition":
                    "attachment; filename=compliance_evaluations.csv"
            }
        )

    except HTTPException:
        raise

    except Exception as exc:
        print("COMPLIANCE EXPORT ERROR:", repr(exc))
        raise HTTPException(
            status_code=500,
            detail="Failed to export compliance evaluations."
        )


# ==========================================
# INCIDENT MANAGEMENT APIs
# ==========================================

@app.post("/api/incidents")
def create_incident(
    request: IncidentCreateRequest,
    current_user: dict = Depends(get_authenticated_user)
):
    try:
        incident = supabase_incident_manager.create_incident(
            client=current_user["client"],
            user_id=current_user["user_id"],
            organization_id=current_user["organization_id"],
            title=request.title,
            description=request.description,
            severity=request.severity,
            assigned_to=request.assigned_to
        )

        incident_id = (
            incident.get("incident_id")
            or incident.get("id")
        )

        if not incident_id:
            raise RuntimeError("Created incident ID was not returned.")

        record_audit(
            current_user,
            "INCIDENT_CREATED",
            "incident",
            incident_id,
            {
                "title": incident.get("title", request.title),
                "severity": incident.get("severity", request.severity)
            }
        )

        return {
            "status": "success",
            "message": "Incident created and saved to Supabase.",
            "incident": incident
        }

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    except HTTPException:
        raise

    except Exception as exc:
        print("SUPABASE INCIDENT CREATION ERROR:", repr(exc))
        raise HTTPException(
            status_code=500,
            detail="Failed to create incident."
        )


@app.get("/api/incidents")
def get_all_incidents(
    current_user: dict = Depends(get_authenticated_user)
):
    try:
        incidents = supabase_incident_manager.get_all_incidents(
            client=current_user["client"]
        )

        return {
            "status": "success",
            "total_incidents": len(incidents),
            "incidents": incidents
        }

    except Exception as exc:
        print("SUPABASE INCIDENT FETCH ERROR:", repr(exc))
        raise HTTPException(
            status_code=500,
            detail="Failed to fetch incidents."
        )


@app.get("/api/incidents/{incident_id}")
def get_incident(
    incident_id: str,
    current_user: dict = Depends(get_authenticated_user)
):
    try:
        incident = supabase_incident_manager.get_incident(
            client=current_user["client"],
            incident_id=incident_id
        )

        if incident is None:
            raise HTTPException(
                status_code=404,
                detail="Incident not found."
            )

        return {
            "status": "success",
            "incident": incident
        }

    except HTTPException:
        raise

    except Exception as exc:
        print("SUPABASE INCIDENT FETCH ERROR:", repr(exc))
        raise HTTPException(
            status_code=500,
            detail="Failed to fetch incident."
        )


@app.get("/api/incidents/{incident_id}/history")
def get_incident_history(
    incident_id: str,
    current_user: dict = Depends(get_authenticated_user)
):
    try:
        incident = supabase_incident_manager.get_incident(
            client=current_user["client"],
            incident_id=incident_id
        )

        if incident is None:
            raise HTTPException(
                status_code=404,
                detail="Incident not found."
            )

        history = incident.get("history", [])

        return {
            "status": "success",
            "incident_id": incident_id,
            "total_history_records": len(history),
            "history": history
        }

    except HTTPException:
        raise

    except Exception as exc:
        print("SUPABASE INCIDENT HISTORY ERROR:", repr(exc))
        raise HTTPException(
            status_code=500,
            detail="Failed to fetch incident history."
        )


@app.patch("/api/incidents/{incident_id}/status")
def update_incident_status(
    incident_id: str,
    request: IncidentStatusRequest,
    current_user: dict = Depends(get_authenticated_user)
):
    try:
        incident = supabase_incident_manager.update_incident_status(
            client=current_user["client"],
            user_id=current_user["user_id"],
            incident_id=incident_id,
            status=request.status
        )

        if not incident:
            raise HTTPException(
                status_code=404,
                detail="Incident not found."
            )

        record_audit(
            current_user,
            "INCIDENT_STATUS_UPDATED",
            "incident",
            incident_id,
            {
                "new_status": incident.get("status", request.status)
            }
        )

        return {
            "status": "success",
            "message": "Incident status updated successfully.",
            "incident": incident
        }

    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))

    except HTTPException:
        raise

    except Exception as exc:
        print("SUPABASE INCIDENT STATUS UPDATE ERROR:", repr(exc))
        raise HTTPException(
            status_code=500,
            detail="Failed to update incident status."
        )


@app.patch("/api/incidents/{incident_id}/assign")
def assign_incident(
    incident_id: str,
    request: IncidentAssignmentRequest,
    current_user: dict = Depends(get_authenticated_user)
):
    try:
        incident = supabase_incident_manager.assign_incident(
            client=current_user["client"],
            user_id=current_user["user_id"],
            incident_id=incident_id,
            assigned_to=request.assigned_to
        )

        if not incident:
            raise HTTPException(
                status_code=404,
                detail="Incident not found."
            )

        record_audit(
            current_user,
            "INCIDENT_ASSIGNED",
            "incident",
            incident_id,
            {
                "assigned_to": incident.get(
                    "assigned_to",
                    request.assigned_to
                )
            }
        )

        return {
            "status": "success",
            "message": "Incident assigned successfully.",
            "incident": incident
        }

    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))

    except HTTPException:
        raise

    except Exception as exc:
        print("SUPABASE INCIDENT ASSIGNMENT ERROR:", repr(exc))
        raise HTTPException(
            status_code=500,
            detail="Failed to assign incident."
        )
