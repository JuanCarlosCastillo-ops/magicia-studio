from __future__ import annotations

from typing import Any

from app.services import repository as repo
from app.services.excellence import evaluate_document_studio_payload


def _gate(name: str, passed: bool, severity: str, detail: str) -> dict[str, Any]:
    return {"name": name, "passed": passed, "severity": severity, "detail": detail}


def evaluate_course_quality(course_id: str) -> dict[str, Any]:
    course = repo.get_course(course_id)
    if not course:
        return {"ok": False, "course_id": course_id, "error": "course_not_found", "gates": []}

    artifacts = repo.list_artifacts(course_id)
    by_kind = {a["kind"]: a for a in artifacts}
    gates: list[dict[str, Any]] = []

    planning = by_kind.get("planning_agent")
    plan = (planning or {}).get("payload", {}).get("plan", [])
    gates.append(_gate("plan_exists", bool(plan), "critical", "Debe existir planificación semanal."))
    gates.append(
        _gate(
            "plan_covers_all_weeks",
            len(plan) == int(course["weeks"]),
            "high",
            f"Plan generó {len(plan)} semanas de {course['weeks']} esperadas.",
        )
    )
    gates.append(
        _gate(
            "plan_has_class_flow",
            all(len(item.get("class_flow", [])) >= 4 for item in plan) if plan else False,
            "high",
            "Cada semana debe tener secuencia didáctica, no solo tema.",
        )
    )

    assessment = by_kind.get("assessment_agent")
    assignments = (assessment or {}).get("payload", {}).get("assignments", [])
    rubric_ok = all(sum(c.get("points", 0) for c in a.get("rubric", [])) == a.get("points_possible", 100) for a in assignments)
    instructions_ok = all(len(a.get("student_instructions", [])) >= 3 for a in assignments) if assignments else False
    gates.append(_gate("assignments_exist", bool(assignments), "high", "Debe existir al menos una tarea sugerida."))
    gates.append(_gate("rubrics_match_points", rubric_ok, "high", "Cada rúbrica debe sumar los puntos de la tarea."))
    gates.append(_gate("student_instructions_clear", instructions_ok, "high", "Cada tarea debe incluir instrucciones claras para estudiante."))

    document_studio = by_kind.get("document_studio_agent")
    doc_payload = (document_studio or {}).get("payload", {})
    doc_review = evaluate_document_studio_payload(doc_payload) if doc_payload else {"score": 0, "packs": 0, "readiness": "missing"}
    gates.append(_gate("document_studio_exists", bool(document_studio), "critical", "Debe existir Document Studio."))
    gates.append(
        _gate(
            "lesson_packs_for_all_weeks",
            doc_review.get("packs") == int(course["weeks"]),
            "critical",
            f"Document Studio generó {doc_review.get('packs', 0)} paquetes de {course['weeks']} semanas.",
        )
    )
    gates.append(
        _gate(
            "document_quality_90_plus",
            doc_review.get("score", 0) >= 90,
            "critical",
            f"Puntaje Document Studio: {doc_review.get('score', 0)} / 100.",
        )
    )

    grading = by_kind.get("grading_agent")
    policy = (grading or {}).get("payload", {}).get("gradebook_policy", {})
    gates.append(
        _gate(
            "grade_policy_sums_100",
            sum(policy.values()) == 100 if policy else False,
            "critical",
            f"La política de notas suma {sum(policy.values()) if policy else 0}.",
        )
    )

    self_review = by_kind.get("self_review_agent")
    self_payload = (self_review or {}).get("payload", {})
    gates.append(
        _gate(
            "self_review_demo_ready",
            self_payload.get("readiness") == "demo_ready_no_lms",
            "critical",
            self_payload.get("final_gate", "Sin revisión interna"),
        )
    )

    auditor = by_kind.get("auditor_agent")
    gates.append(_gate("auditor_artifact_exists", bool(auditor), "high", "Debe existir artefacto de auditoría."))

    pending = [g for g in gates if not g["passed"]]
    critical = [g for g in pending if g["severity"] == "critical"]
    score = round(100 * (len(gates) - len(pending)) / len(gates), 1) if gates else 0
    readiness = "activation_ready_no_lms" if not critical and score >= 90 else "needs_review"

    return {
        "ok": not critical,
        "course_id": course_id,
        "course_title": course["title"],
        "readiness": readiness,
        "score": score,
        "document_studio_review": doc_review,
        "gates": gates,
        "pending_count": len(pending),
        "critical_pending_count": len(critical),
    }
