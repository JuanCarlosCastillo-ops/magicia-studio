from __future__ import annotations

from typing import Any

from app.agents.base import AgentResult, BaseAgent
from app.services.capabilities import get_capabilities


class LMSOpsAgent(BaseAgent):
    name = "lms_ops_agent"

    def run(self, course: dict[str, Any], context: dict[str, Any] | None = None) -> AgentResult:
        assignments = (context or {}).get("assignments", [])
        payload = {
            "mission": "Convertir artefactos aprobados en acciones LMS seguras y trazables.",
            "recommended_first_connector": "moodle_or_canvas",
            "lms_mapping": {
                "plan": "módulos/semanas del curso",
                "materials": "archivos, páginas o recursos semanales",
                "assignments": "tareas en borrador hasta aprobación docente",
                "announcements": "avisos revisados por docente",
                "grades": "actualización individual con evidencia y aprobación",
            },
            "publish_queue_preview": [
                {"action": "publish_assignment", "title": a.get("title"), "risk": "medium", "state": "needs_teacher_approval"}
                for a in assignments
            ],
            "connector_capability_matrix": get_capabilities(),
        }
        return AgentResult(self.name, "Plan operativo de publicación LMS", payload, requires_approval=False)
