from __future__ import annotations

from dataclasses import asdict

from fastapi import APIRouter, Depends, HTTPException

from app.core.config import settings
from app.core.security import get_current_user, has_course_access, require_roles
from app.lms import get_connector
from app.schemas import LMSConnectionCreate, LMSPublishRequest
from app.services import repository as repo
from app.services.audit import log_event
from app.services.policies import preflight_action

router = APIRouter(prefix="/api/lms", tags=["lms"])


@router.get("/connections")
def list_connections(user: dict = Depends(get_current_user)) -> list[dict]:
    if user["role"] in {"admin", "coordinator"}:
        return repo.list_lms_connections()
    return repo.list_lms_connections(owner_user_id=user["id"])


@router.post("/connections")
def create_connection(payload: LMSConnectionCreate, user: dict = Depends(require_roles("admin", "coordinator", "teacher"))) -> dict:
    conn = repo.create_lms_connection(
        owner_user_id=user["id"],
        connector=payload.connector,
        label=payload.label,
        base_url=payload.base_url,
        secrets_present=payload.secrets_present,
        status=payload.status,
    )
    log_event(user["email"], "lms.connection.created", "lms_connection", conn["id"], {"connector": payload.connector, "status": payload.status})
    return conn


@router.post("/execute/{approval_id}")
def execute_approved_action(approval_id: str, payload: LMSPublishRequest, user: dict = Depends(require_roles("admin", "coordinator", "teacher", "reviewer"))) -> dict:
    approval = repo.get_approval(approval_id)
    if not approval:
        raise HTTPException(404, "Approval not found")
    course = repo.get_course(approval["course_id"])
    if not has_course_access(user, course):
        raise HTTPException(404, "Approval not found")
    if approval["status"] != "approved":
        raise HTTPException(409, "Only approved actions can be executed.")

    dry_run = settings.dry_run if payload.dry_run is None else payload.dry_run
    connector = get_connector(approval["connector"])
    action = approval["action"]
    action_payload = approval["payload"]
    course_id = action_payload.get("lms_course_id") or approval["course_id"]

    preflight = preflight_action(action, approval["connector"], dry_run=dry_run)
    if not preflight["ok"]:
        repo.mark_approval_result(approval_id, "blocked_by_policy", preflight)
        log_event(user["email"], "lms.blocked_by_policy", "approval", approval_id, preflight)
        raise HTTPException(409, preflight)

    if action == "publish_assignment":
        result = connector.publish_assignment(course_id=course_id, assignment=action_payload["assignment"], dry_run=dry_run)
    elif action == "send_announcement":
        result = connector.send_announcement(course_id=course_id, message=action_payload["message"], dry_run=dry_run)
    elif action == "update_grade":
        if not action_payload.get("evidence"):
            raise HTTPException(409, "Grade updates require evidence in the approval payload.")
        result = connector.update_grade(
            course_id=course_id,
            assignment_id=action_payload["assignment_id"],
            student_id=action_payload["student_id"],
            score=float(action_payload["score"]),
            dry_run=dry_run,
        )
    else:
        raise HTTPException(400, f"Unsupported action: {action}")

    result_dict = asdict(result)
    result_dict["preflight"] = preflight
    result_dict["executed_by"] = user["email"]
    repo.mark_approval_result(approval_id, "executed" if result.ok else "execution_failed", result_dict)
    log_event(user["email"], "lms.execute", "approval", approval_id, result_dict)
    return result_dict
