from __future__ import annotations

from typing import Any

from app.agents.base import AgentResult, BaseAgent


class MaterialsAgent(BaseAgent):
    name = "materials_agent"

    def run(self, course: dict[str, Any], context: dict[str, Any] | None = None) -> AgentResult:
        plan = (context or {}).get("plan", [])
        materials = []
        for item in plan:
            topic = item["topic"]
            materials.append(
                {
                    "week": item["week"],
                    "topic": topic,
                    "lesson_intent": item["learning_outcome"],
                    "deck_outline": [
                        "Título + resultado de aprendizaje",
                        "Pregunta esencial de la semana",
                        "Por qué importa en contexto profesional",
                        "Concepto central explicado en lenguaje claro",
                        "Procedimiento paso a paso",
                        "Ejemplo trabajado",
                        "Error frecuente y cómo evitarlo",
                        "Actividad guiada",
                        "Discusión de resultados",
                        "Mini evaluación",
                        "Criterio de excelencia",
                        "Cierre + ticket de salida",
                    ],
                    "teacher_notes": [
                        f"Usar un caso concreto para explicar {topic}.",
                        "No avanzar sin evidencia corta de comprensión.",
                        "Cerrar con un criterio de calidad observable.",
                    ],
                    "student_handout_sections": [
                        "Qué aprenderás", "Ideas clave", "Ejemplo trabajado", "Práctica", "Autoevaluación"
                    ],
                    "practice": [
                        "Ejercicio básico de verificación.",
                        "Caso aplicado al contexto de la materia.",
                        "Pregunta de reflexión corta con evidencia.",
                    ],
                    "quality_bar": "Debe poder usarse por un profesor sin reescribir desde cero.",
                }
            )
        return AgentResult(
            self.name,
            "Materiales didácticos estructurados",
            {"materials": materials, "format": "teacher_ready_outline", "no_lms_ready": True},
            requires_approval=True,
        )
