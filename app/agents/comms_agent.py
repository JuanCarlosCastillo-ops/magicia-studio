from __future__ import annotations

from typing import Any

from app.agents.base import AgentResult, BaseAgent


class CommsAgent(BaseAgent):
    name = "comms_agent"

    def run(self, course: dict[str, Any], context: dict[str, Any] | None = None) -> AgentResult:
        plan = (context or {}).get("plan", [])
        announcements = []
        for item in plan:
            week = item.get("week")
            topic = item.get("topic", "tema de la semana")
            outcome = item.get("learning_outcome", "")
            announcements.append(
                {
                    "week": week,
                    "title": f"Semana {week}: {topic}",
                    "body": (
                        f"Hola. Esta semana trabajaremos {topic}. El objetivo es: {outcome} "
                        "Antes de clase revise el material base y llegue con una pregunta concreta. "
                        "Durante la sesión construiremos una evidencia corta de aprendizaje y cerraremos con una aplicación práctica."
                    ),
                    "tone": "claro, cercano y académico",
                    "use": "copiar en Moodle, Classroom, Teams, correo o WhatsApp académico",
                }
            )
        payload = {
            "announcements": announcements,
            "templates": {
                "assignment_reminder": "Hola, recuerden que la tarea {assignment_title} vence el {due_date}. Revisen la rúbrica antes de entregar.",
                "late_submission": "Hola {student_name}, detecté que falta la entrega {assignment_title}. Avísame si tienes algún inconveniente académico.",
                "weekly_summary": "Resumen de la semana {week}: tema visto, actividad realizada y tarea pendiente.",
            },
            "policy": "Los mensajes personalizados deben revisarse antes de enviarse en masa.",
        }
        return AgentResult(self.name, "Avisos docentes listos para copiar", payload, requires_approval=True)
