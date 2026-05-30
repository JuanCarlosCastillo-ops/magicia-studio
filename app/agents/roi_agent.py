from __future__ import annotations

from typing import Any

from app.agents.base import AgentResult, BaseAgent


class ROIAgent(BaseAgent):
    name = "roi_agent"

    def run(self, course: dict[str, Any], context: dict[str, Any] | None = None) -> AgentResult:
        weeks = int(course["weeks"])
        assignments = (context or {}).get("assignments", [])
        estimated = {
            "planning_hours_removed": round(min(weeks * 0.6, 12), 1),
            "materials_hours_removed": round(min(weeks * 0.9, 18), 1),
            "assessment_hours_removed": round(len(assignments) * 0.8, 1),
            "communication_hours_removed": round(min(weeks * 0.2, 4), 1),
            "gradebook_hours_removed": 2.0,
        }
        estimated["total_hours_removed"] = round(sum(estimated.values()), 1)
        payload = {
            "claim": "MagicIA Studio no reemplaza al docente: le devuelve horas operativas.",
            "estimated_hours_removed_per_course_setup": estimated,
            "pilot_metrics_to_measure": [
                "tiempo real antes/después por planificación",
                "número de tareas publicadas sin rehacerlas",
                "errores evitados antes de publicar",
                "horas semanales liberadas para investigación/tutoría",
            ],
            "commercial_line": "Profesor, usted enseña e investiga; MagicIA prepara, ordena, calcula y ejecuta con aprobación.",
        }
        return AgentResult(self.name, "ROI docente y narrativa comercial", payload, requires_approval=False)
