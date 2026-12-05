import os
from typing import Literal
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import json
from pathlib import Path
from guardian.backend.policy_engine import evaluate_policy
from guardian.backend.event_logger import record_event, read_events

app = FastAPI(
    title="AEGIS Privacy Guardian",
    description="Application permission policy service",
    version="0.1.0"
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]
POLICY_FILE = Path(os.environ.get("AEGIS_POLICY_FILE", PROJECT_ROOT / "guardian" / "policies" / "default.json"))


class AccessRequest(BaseModel):
    app_id: str = Field(min_length=1)
    resource: str = Field(min_length=1)

class PermissionUpdate(BaseModel):
    resource: Literal["network", "camera", "microphone", "filesystem"]
    decision: Literal["allow", "deny", "ask"]

def load_policies():
    try:
        with POLICY_FILE.open() as file:
            return json.load(file)
    except (OSError, json.JSONDecodeError):
        raise HTTPException(
            status_code=500,
            detail="Unable to load security policies"
        )


@app.get("/health")
def health():
    return {
        "service": "Privacy Guardian",
        "status": "running",
        "version": "0.1.0"
    }


@app.post("/evaluate")
def evaluate_access(request: AccessRequest):
    policies = load_policies()

    decision = evaluate_policy(
        request.app_id,
        request.resource,
        policies
    )

    record_event(
        request.app_id,
        request.resource,
        decision
    )

    return {
        "app_id": request.app_id,
        "resource": request.resource,
        "decision": decision
    }
@app.get("/events")
def get_security_events():
    return {"events": read_events()}
@app.get("/applications")
def list_applications():
    policies = load_policies()

    return {
        "applications": policies.get("applications", {})
    }


@app.get("/applications/{app_id}")
def get_application(app_id: str):
    policies = load_policies()
    applications = policies.get("applications", {})

    if app_id not in applications:
        raise HTTPException(
            status_code=404,
            detail="Application not registered"
        )

    return {
        "app_id": app_id,
        "permissions": applications[app_id]
    }


@app.put("/applications/{app_id}")
def update_application(app_id: str, update: PermissionUpdate):
    if not app_id.strip() or "/" in app_id:
        raise HTTPException(status_code=400, detail="Invalid application ID")

    policies = load_policies()
    applications = policies.setdefault("applications", {})

    applications.setdefault(app_id, {})[update.resource] = update.decision

    temporary_file = POLICY_FILE.with_suffix(".tmp")

    try:
        with temporary_file.open("w", encoding="utf-8") as file:
            json.dump(policies, file, indent=2)

        os.replace(temporary_file, POLICY_FILE)

    except OSError:
        temporary_file.unlink(missing_ok=True)
        raise HTTPException(
            status_code=500,
            detail="Unable to save application policy"
        )

    return {
        "app_id": app_id,
        "resource": update.resource,
        "decision": update.decision,
        "status": "updated"
    }