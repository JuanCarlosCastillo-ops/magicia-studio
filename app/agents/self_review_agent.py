from __future__ import annotations

from typing import Any

from app.agents.base import AgentResult, BaseAgent
from app.services.excellence import evaluate_document_studio_payload


class SelfReviewAgent(BaseAgent):
    name = "self_review_agent"

    def run(self, course: dict[str, Any], context: dict[str, Any] | None = None) -> AgentResult:
        context = context or {}
        doc_payload = context.get("document_studio", {})
        review = evaluate_document_studio_payload(doc_payload) if doc_payload else {
            "score": 0, "readiness": "missing_document_studio", "weak_packs": []
        }
        blockers = []
        if review.get("score", 0) < 90:
            blockers.append("Los paquetes didácticos no alcanzan el estándar 90/100.")
        if not context.get("plan"):
            blockers.append("No existe planificación semanal.")
        if not context.get("assignments"):
            blockers.append("No existen tareas/rúbricas sugeridas.")

        payload = {
            "course_title": course["title"],
            "score": review.get("score", 0),
            "readiness": "demo_ready_no_lms" if not blockers else "revise_before_sharing",
            "blockers": blockers,
            "strengths": [
                "Funciona sin conectar Moodle/Canvas/Google Classroom.",
                "Entrega guías docentes y material estudiante listos para copiar o exportar.",
                "Mantiene revisión humana antes de publicar o usar documentos sensibles.",
            ],
            "final_gate": "APROBADO PARA DEMO DOCENTE" if not blockers else "NO COMPARTIR TODAVÍA",
        }
        return AgentResult(self.name, "Revisión interna de excelencia", payload, requires_approval=False)
