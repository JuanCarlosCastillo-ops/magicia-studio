from __future__ import annotations

from typing import Any

from app.agents.base import AgentResult, BaseAgent
from app.services.document_factory import lesson_pack_for_week
from app.services.excellence import evaluate_document_studio_payload


class DocumentStudioAgent(BaseAgent):
    name = "document_studio_agent"

    def run(self, course: dict[str, Any], context: dict[str, Any] | None = None) -> AgentResult:
        plan = (context or {}).get("plan", [])
        packs = [lesson_pack_for_week(course, item) for item in plan]
        payload = {
            "course_title": course["title"],
            "teacher_name": course["teacher_name"],
            "lesson_packs": packs,
            "document_types": [
                "guía docente", "guía del estudiante", "esquema de diapositivas", "mini quiz", "aviso listo para copiar"
            ],
            "quality_contract": {
                "standard": "Cada documento debe ser claro, didáctico, accionable, alineado al resultado de aprendizaje y revisable por evidencia.",
                "no_lms_ready": True,
                "teacher_approval_required": True,
            },
        }
        payload["internal_review"] = evaluate_document_studio_payload(payload)
        return AgentResult(self.name, "Document Studio: paquetes didácticos listos para docente", payload, requires_approval=True)
