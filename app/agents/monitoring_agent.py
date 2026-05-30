from __future__ import annotations

from typing import Any

from app.agents.base import AgentResult, BaseAgent


class MonitoringAgent(BaseAgent):
    name = "monitoring_agent"

    def run(self, course: dict[str, Any], context: dict[str, Any] | None = None) -> AgentResult:
        payload = {
            "early_warning_rules": [
                {"name": "sin_entregas", "condition": "2 tareas consecutivas no entregadas", "severity": "alta"},
                {"name": "bajo_promedio", "condition": "promedio < 65", "severity": "media"},
                {"name": "entrega_tardia_recurrente", "condition": "3 entregas tardías", "severity": "media"},
            ],
            "dashboard_cards": ["pendientes de calificar", "riesgo académico", "entregas atrasadas", "promedio por actividad"],
            "privacy_note": "Solo mostrar datos necesarios para el docente autorizado.",
        }
        return AgentResult(self.name, "Reglas de seguimiento estudiantil", payload, requires_approval=False)
