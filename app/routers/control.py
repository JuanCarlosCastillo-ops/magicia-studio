from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse

from app.core.security import get_current_user, has_course_access, require_roles
from app.schemas import ExportResponse
from app.services import repository as repo
from app.services.capabilities import get_capabilities
from app.services.exports import export_course_bundle, teacher_preview
from app.services.policies import ACTION_POLICIES, get_action_policy
from app.services.quality import evaluate_course_quality

router = APIRouter(prefix="/api/control", tags=["control-tower"])


@router.get("/capability-matrix")
def capability_matrix(user: dict = Depends(get_current_user)) -> dict:
    return {
        "connectors": get_capabilities(),
        "principle": "API oficial + aprobación humana + auditoría + LMS desactivado por defecto",
        "viewer_role": user["role"],
    }


@router.get("/policies")
def policies(user: dict = Depends(get_current_user)) -> dict:
    return {"actions": {name: get_action_policy(name) for name in ACTION_POLICIES}, "viewer_role": user["role"]}


@router.get("/quality/{course_id}")
def quality(course_id: str, user: dict = Depends(get_current_user)) -> dict:
    course = repo.get_course(course_id)
    if not has_course_access(user, course):
        raise HTTPException(404, "Course not found")
    result = evaluate_course_quality(course_id)
    if not result.get("ok") and result.get("error") == "course_not_found":
        raise HTTPException(404, "Course not found")
    return result


@router.post("/export-course/{course_id}", response_model=ExportResponse)
def export_course(course_id: str, user: dict = Depends(require_roles("admin", "coordinator", "teacher", "reviewer"))) -> dict:
    course = repo.get_course(course_id)
    if not has_course_access(user, course):
        raise HTTPException(404, "Course not found")
    result = export_course_bundle(course_id)
    if not result.get("ok") and result.get("error") == "course_not_found":
        raise HTTPException(404, "Course not found")
    if result.get("ok"):
        repo.update_course_status(course_id, "exported")
    return result


@router.get("/teacher-preview/{course_id}")
def preview_course(course_id: str, user: dict = Depends(get_current_user)) -> dict:
    course = repo.get_course(course_id)
    if not has_course_access(user, course):
        raise HTTPException(404, "Course not found")
    result = teacher_preview(course_id)
    if not result.get("ok") and result.get("error") == "course_not_found":
        raise HTTPException(404, "Course not found")
    return result


@router.get("/export-course/{course_id}/download")
def download_export(course_id: str, user: dict = Depends(require_roles("admin", "coordinator", "teacher", "reviewer"))) -> FileResponse:
    course = repo.get_course(course_id)
    if not has_course_access(user, course):
        raise HTTPException(404, "Course not found")
    result = export_course_bundle(course_id)
    if not result.get("ok"):
        raise HTTPException(404, "Course not found")
    repo.update_course_status(course_id, "exported")
    zip_path = Path(result["zip_file"])
    filename = zip_path.name
    return FileResponse(str(zip_path), media_type="application/zip", filename=filename)


@router.get("/activation-readiness/{course_id}")
def activation_readiness(course_id: str, user: dict = Depends(get_current_user)) -> dict:
    course = repo.get_course(course_id)
    if not has_course_access(user, course):
        raise HTTPException(404, "Course not found")
    result = evaluate_course_quality(course_id)
    if not result.get("ok") and result.get("error") == "course_not_found":
        raise HTTPException(404, "Course not found")
    return {
        "course_id": course_id,
        "ready_to_share_with_teachers": result.get("readiness") == "activation_ready_no_lms",
        "readiness": result.get("readiness"),
        "score": result.get("score"),
        "critical_pending_count": result.get("critical_pending_count"),
        "next_action": "export_course_pack_and_deploy" if result.get("readiness") == "activation_ready_no_lms" else "fix_quality_gates",
        "principle": "Valor inmediato sin LMS; LMS real queda detrás de credenciales, sandbox, permisos y aprobación.",
    }


@router.get("/metrics")
def metrics(user: dict = Depends(get_current_user)) -> dict:
    courses = repo.list_courses_for_user(user)
    course_ids = {c["id"] for c in courses}
    artifacts = [a for a in repo.list_artifacts() if a["course_id"] in course_ids]
    approvals = [a for a in repo.list_approvals() if a["course_id"] in course_ids]
    estimated_minutes_saved = 0
    for artifact in artifacts:
        if artifact["kind"] == "planning_agent":
            estimated_minutes_saved += 180
        elif artifact["kind"] == "materials_agent":
            estimated_minutes_saved += 240
        elif artifact["kind"] == "assessment_agent":
            estimated_minutes_saved += 180
        elif artifact["kind"] == "document_studio_agent":
            estimated_minutes_saved += 300
        elif artifact["kind"] == "grading_agent":
            estimated_minutes_saved += 60
        elif artifact["kind"] == "comms_agent":
            estimated_minutes_saved += 45
    return {
        "courses": len(courses),
        "artifacts": len(artifacts),
        "approvals_total": len(approvals),
        "approvals_pending": len([a for a in approvals if a["status"] == "pending"]),
        "approvals_executed": len([a for a in approvals if a["status"] == "executed"]),
        "high_risk_pending": len([a for a in approvals if a.get("risk") == "high" and a["status"] == "pending"]),
        "estimated_hours_saved_demo": round(estimated_minutes_saved / 60, 1),
        "default_mode": "no_lms_teacher_pack",
        "note": "Estimación conservadora para piloto; medir con tiempos reales del docente.",
    }
