from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query

from app.core.security import get_current_user, has_course_access, require_roles
from app.schemas import ApprovalDecision, ApprovalResponse
from app.services import repository as repo
from app.services.audit import log_event

router = APIRouter(prefix="/api/approvals", tags=["approvals"])


@router.get("", response_model=list[ApprovalResponse])
def list_approvals(status: str | None = Query(default=None), user: dict = Depends(get_current_user)) -> list[dict]:
    approvals = repo.list_approvals(status=status)
    if user["role"] in {"admin", "coordinator", "reviewer"} or user.get("id") == "operator":
        return approvals
    allowed = []
    for approval in approvals:
        course = repo.get_course(approval["course_id"])
        if has_course_access(user, course):
            allowed.append(approval)
    return allowed


@router.post("/{approval_id}/decide", response_model=ApprovalResponse)
def decide_approval(
    approval_id: str,
    payload: ApprovalDecision,
    user: dict = Depends(require_roles("admin", "coordinator", "teacher", "reviewer")),
) -> dict:
    existing = repo.get_approval(approval_id)
    if not existing:
        raise HTTPException(404, "Approval not found")
    course = repo.get_course(existing["course_id"])
    if not has_course_access(user, course):
        raise HTTPException(404, "Approval not found")
    if existing["status"] not in {"pending", "approved", "rejected"}:
        raise HTTPException(409, f"Cannot decide approval with status {existing['status']}")

    # High-risk grade updates require the course owner/professor, reviewer, coordinator or admin.
    if existing.get("risk") == "high" and user["role"] == "viewer":
        raise HTTPException(403, "High-risk academic actions require authorized review.")

    updated = repo.decide_approval(
        approval_id=approval_id,
        status=payload.decision,
        decided_by=user["email"],
        result={"note": payload.note, "role": user["role"]} if payload.note else {"role": user["role"]},
    )
    log_event(user["email"], f"approval.{payload.decision}", "approval", approval_id, {"note": payload.note, "risk": existing.get("risk")})
    if not updated:
        raise HTTPException(404, "Approval not found after update")
    return updated
