from __future__ import annotations

from typing import Any

from app.agents.base import AgentResult, BaseAgent


class AssessmentAgent(BaseAgent):
    name = "assessment_agent"

    def run(self, course: dict[str, Any], context: dict[str, Any] | None = None) -> AgentResult:
        plan = (context or {}).get("plan", [])
        assignments = []
        for item in plan:
            topic = item["topic"]
            if item["week"] % 2 == 0 or item["week"] == 1:
                assignments.append(
                    {
                        "title": f"Evidencia semana {item['week']}: {topic[:70]}",
                        "description": (
                            f"Resolver un caso aplicado sobre {topic}. La entrega debe incluir: contexto, datos o supuestos, "
                            "procedimiento, resultado, validación, conclusión profesional y reflexión breve."
                        ),
                        "student_instructions": [
                            "Lee el caso y marca los datos relevantes.",
                            "Explica el procedimiento con pasos numerados.",
                            "Incluye resultado y validación de sentido común/técnico.",
                            "Cierra con una conclusión profesional de máximo 100 palabras.",
                        ],
                        "points_possible": 100,
                        "due_week": item["week"],
                        "estimated_student_time_minutes": 60,
                        "rubric": [
                            {"criterion": "Comprensión del problema", "points": 20, "evidence_expected": "identifica datos, pregunta y restricciones"},
                            {"criterion": "Procedimiento / desarrollo", "points": 30, "evidence_expected": "pasos claros, ordenados y verificables"},
                            {"criterion": "Aplicación y criterio", "points": 25, "evidence_expected": "decisión o resultado justificado"},
                            {"criterion": "Validación y reflexión", "points": 15, "evidence_expected": "revisa coherencia y reconoce límites"},
                            {"criterion": "Claridad y presentación", "points": 10, "evidence_expected": "entrega limpia y comprensible"},
                        ],
                        "feedback_template": "Buen avance en ____. Para mejorar, revisa ____ y justifica ____ con evidencia.",
                        "publish_state": "local_export_first_lms_later",
                        "anti_hallucination_rule": "La tarea debe verificarse contra sílabo, resultado de aprendizaje y nivel del curso antes de usarse.",
                    }
                )
        payload = {
            "assignments": assignments,
            "default_policy": "usar/exportar localmente primero; LMS deshabilitado hasta credenciales y aprobación",
            "teacher_review_questions": [
                "¿La tarea coincide con el resultado de aprendizaje?",
                "¿La rúbrica suma 100 puntos?",
                "¿El estudiante puede entender qué entregar sin preguntarle al profesor?",
                "¿La tarea evalúa aplicación y criterio, no solo memoria?",
            ],
        }
        return AgentResult(self.name, "Tareas, rúbricas e instrucciones listas para usar", payload, requires_approval=True)
