from __future__ import annotations

from typing import Any

from app.agents.base import AgentResult, BaseAgent


class GradingAgent(BaseAgent):
    name = "grading_agent"

    def run(self, course: dict[str, Any], context: dict[str, Any] | None = None) -> AgentResult:
        payload = {
            "gradebook_policy": {
                "tareas": 30,
                "participacion": 10,
                "proyecto": 30,
                "examen": 30,
            },
            "rules": [
                "Ninguna nota final se sube sin aprobación explícita del docente.",
                "Toda modificación genera evento de auditoría.",
                "Las ponderaciones deben sumar 100 antes de calcular promedios.",
            ],
            "formula": "promedio_ponderado = sum(nota_i * peso_i) / sum(pesos)",
        }
        return AgentResult(self.name, "Política de calificación y promedios", payload, requires_approval=True)

    @staticmethod
    def calculate_weighted_average(items: list[dict[str, float]]) -> dict[str, Any]:
        total_weight = sum(float(item["weight"]) for item in items)
        if total_weight <= 0:
            raise ValueError("La suma de pesos debe ser mayor que cero.")
        score = sum(float(item["score"]) * float(item["weight"]) for item in items) / total_weight
        return {
            "final_score": round(score, 2),
            "total_weight": round(total_weight, 2),
            "normalized": round(total_weight, 2) != 100,
            "items": items,
        }
