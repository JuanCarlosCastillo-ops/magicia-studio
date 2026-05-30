from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from app.agents import CourseFederationOrchestrator
from app.agents.grading_agent import GradingAgent
from app.core.config import settings
from app.core.security import get_current_user, has_course_access, require_roles
from app.schemas import (
    GradeCalculationRequest,
    GradeCalculationResponse,
    GradeUpdateQueueRequest,
    WorkflowRequest,
)
from app.services import repository as repo
from app.services.audit import log_event
from app.services.policies import enrich_payload_with_policy
from app.services.material_ingestion import build_source_context

router = APIRouter(prefix="/api/agents", tags=["agents"])


@router.post("/run-course-federation")
def run_course_federation(payload: WorkflowRequest, user: dict = Depends(require_roles("admin", "coordinator", "teacher"))) -> dict:
    course = repo.get_course(payload.course_id)
    if not has_course_access(user, course):
        raise HTTPException(404, "Course not found")

    sources = repo.list_course_sources(payload.course_id)
    source_context = build_source_context(sources)
    enriched_course = dict(course)
    if source_context:
        enriched_course["syllabus"] = f"{course.get('syllabus','')}\n\n{source_context}"
        enriched_course["source_files"] = [s.get("filename") for s in sources]

    orchestrator = CourseFederationOrchestrator()
    results = orchestrator.run(enriched_course)
    artifacts = []
    approvals = []
    connector = (payload.connector or settings.default_lms_connector or "no_lms").strip().lower()
    lms_course_id = payload.target_lms_course_id or payload.course_id
    lms_actions_enabled = payload.create_publish_approvals and connector not in {"no_lms", "none", "local"}

    for result in results:
        artifact = repo.create_artifact(
            course_id=payload.course_id,
            kind=result.agent,
            title=result.title,
            payload=result.payload,
            status="needs_review" if result.requires_approval else "ready",
        )
        artifacts.append(artifact)

        if lms_actions_enabled and result.agent == "assessment_agent":
            for assignment in result.payload.get("assignments", []):
                action_payload = enrich_payload_with_policy(
                    "publish_assignment",
                    connector,
                    {"lms_course_id": lms_course_id, "assignment": assignment},
                )
                approvals.append(
                    repo.create_approval(
                        artifact_id=artifact["id"],
                        course_id=payload.course_id,
                        action="publish_assignment",
                        connector=connector,
                        payload=action_payload,
                    )
                )
        if lms_actions_enabled and result.agent == "comms_agent":
            action_payload = enrich_payload_with_policy(
                "send_announcement",
                connector,
                {
                    "lms_course_id": lms_course_id,
                    "message": {
                        "title": f"Inicio operativo: {course['title']}",
                        "body": "El curso ya tiene planificación, tareas, rúbricas y avisos base preparados para revisión docente.",
                    },
                },
            )
            approvals.append(
                repo.create_approval(
                    artifact_id=artifact["id"],
                    course_id=payload.course_id,
                    action="send_announcement",
                    connector=connector,
                    payload=action_payload,
                )
            )

    repo.update_course_status(payload.course_id, "generated")
    log_event(
        user["email"],
        "federation.run",
        "course",
        payload.course_id,
        {"artifacts": len(artifacts), "approvals": len(approvals), "connector": connector, "lms_actions_enabled": lms_actions_enabled, "sources": len(sources)},
    )
    return {"course_id": payload.course_id, "mode": "no_lms_teacher_pack" if not lms_actions_enabled else "lms_approval_flow", "artifacts": artifacts, "approvals": approvals}


@router.post("/gradebook/calculate", response_model=GradeCalculationResponse)
def calculate_grade(payload: GradeCalculationRequest, user: dict = Depends(get_current_user)) -> dict:
    details = GradingAgent.calculate_weighted_average([item.model_dump() for item in payload.items])
    log_event(user["email"], "gradebook.calculated", "student", payload.student_id, {"final_score": details["final_score"]})
    return {
        "student_id": payload.student_id,
        "final_score": details["final_score"],
        "status": "calculated_not_published",
        "details": details,
    }


@router.post("/gradebook/queue-update")
def queue_grade_update(payload: GradeUpdateQueueRequest, user: dict = Depends(require_roles("admin", "coordinator", "teacher", "reviewer"))) -> dict:
    course = repo.get_course(payload.course_id)
    if not has_course_access(user, course):
        raise HTTPException(404, "Course not found")

    artifact = repo.create_artifact(
        course_id=payload.course_id,
        kind="grade_update_request",
        title=f"Actualización de nota: {payload.student_id}",
        payload={**payload.model_dump(), "requested_by": user["email"]},
        status="needs_review",
    )
    action_payload = enrich_payload_with_policy(
        "update_grade",
        payload.connector,
        {
            "lms_course_id": payload.lms_course_id or payload.course_id,
            "assignment_id": payload.assignment_id,
            "student_id": payload.student_id,
            "score": payload.score,
            "evidence": payload.evidence,
            "requested_by": user["email"],
        },
    )
    approval = repo.create_approval(
        artifact_id=artifact["id"],
        course_id=payload.course_id,
        action="update_grade",
        connector=payload.connector,
        payload=action_payload,
        risk="high",
        requires_second_review=True,
    )
    log_event(user["email"], "grade_update.queued", "approval", approval["id"], {"course_id": payload.course_id, "risk": "high"})
    return {"artifact": artifact, "approval": approval}
