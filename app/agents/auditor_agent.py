from __future__ import annotations

from typing import Any

from app.agents.base import AgentResult, BaseAgent
from app.services.policies import get_action_policy


class AuditorAgent(BaseAgent):
    name = "auditor_agent"

    def run(self, course: dict[str, Any], context: dict[str, Any] | None = None) -> AgentResult:
        actions = (context or {}).get("actions", [])
        policies = [get_action_policy(action.get("action", "unknown")) for action in actions]
        payload = {
            "human_approval_required_for": [
                "publicar tareas",
                "enviar mensajes masivos",
                "actualizar calificaciones",
                "cambiar ponderaciones",
                "usar datos reales de estudiantes",
            ],
            "audit_checklist": [
                "¿La tarea coincide con el sílabo?",
                "¿La rúbrica es clara y suma 100?",
                "¿La fecha de entrega es correcta?",
                "¿La nota calculada tiene evidencia?",
                "¿El conector usa permisos oficiales?",
                "¿Se mantiene EDUPILOT_DRY_RUN=true hasta sandbox autorizado?",
            ],
            "planned_actions_count": len(actions),
            "action_policies": policies,
            "red_lines": [
                "No usar scraping de sesiones ni contraseñas personales.",
                "No subir notas finales sin aprobación humana.",
                "No cargar datos reales de estudiantes sin autorización institucional.",
            ],
        }
        return AgentResult(self.name, "Control Tower: auditoría y aprobación humana", payload, requires_approval=False)
