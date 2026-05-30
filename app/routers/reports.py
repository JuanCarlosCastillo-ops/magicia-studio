from __future__ import annotations

from collections import Counter

from fastapi import APIRouter, Depends, HTTPException

from app.core.security import get_current_user, has_course_access
from app.services import repository as repo
from app.services.audit import list_events
from app.services.quality import evaluate_course_quality

router = APIRouter(prefix="/api/reports", tags=["reports"])


@router.get("/dashboard")
def dashboard(user: dict = Depends(get_current_user)) -> dict:
    courses = repo.list_courses_for_user(user)
    course_ids = {c["id"] for c in courses}
    artifacts = [a for a in repo.list_artifacts() if a["course_id"] in course_ids]
    approvals = [a for a in repo.list_approvals() if a["course_id"] in course_ids]
    by_status = Counter(a["status"] for a in approvals)
    by_risk = Counter(a.get("risk", "medium") for a in approvals)
    qualities = []
    for course in courses:
        q = evaluate_course_quality(course["id"])
        if q.get("ok"):
            qualities.append(q.get("score", 0))
    return {
        "scope": "institution" if user["role"] in {"admin", "coordinator", "reviewer"} else "my_courses",
        "courses": len(courses),
        "artifacts": len(artifacts),
        "approval_status": dict(by_status),
        "approval_risk": dict(by_risk),
        "average_quality_score": round(sum(qualities) / len(qualities), 1) if qualities else 0,
        "ready_courses": len([q for q in qualities if q >= 90]),
        "latest_audit_events": list_events(limit=20),
    }


@router.get("/course/{course_id}")
def course_report(course_id: str, user: dict = Depends(get_current_user)) -> dict:
    course = repo.get_course(course_id)
    if not has_course_access(user, course):
        raise HTTPException(404, "Course not found")
    artifacts = repo.list_artifacts(course_id)
    approvals = [a for a in repo.list_approvals() if a["course_id"] == course_id]
    quality = evaluate_course_quality(course_id)
    return {
        "course": course,
        "artifacts_count": len(artifacts),
        "artifacts_by_kind": dict(Counter(a["kind"] for a in artifacts)),
        "approvals_count": len(approvals),
        "approvals_by_status": dict(Counter(a["status"] for a in approvals)),
        "approvals_by_risk": dict(Counter(a.get("risk", "medium") for a in approvals)),
        "quality": quality,
        "recommendation": "Listo para compartir como paquete docente" if quality.get("score", 0) >= 90 else "Debe regenerarse o revisarse antes de compartir",
    }
