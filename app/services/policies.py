from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

from app.services.capabilities import get_connector_capability


@dataclass(frozen=True)
class ActionPolicy:
    action: str
    label: str
    risk: str
    requires_teacher_approval: bool
    requires_operator_token: bool
    real_write_allowed: bool
    default_dry_run: bool
    capability: str
    guardrails: list[str]


ACTION_POLICIES: dict[str, ActionPolicy] = {
    "export_teacher_pack": ActionPolicy(
        action="export_teacher_pack",
        label="Exportar paquete docente local",
        risk="low",
        requires_teacher_approval=False,
        requires_operator_token=True,
        real_write_allowed=True,
        default_dry_run=False,
        capability="export_teacher_pack",
        guardrails=[
            "No contiene credenciales.",
            "No publica en LMS.",
            "Debe revisarse antes de entregar oficialmente a estudiantes.",
        ],
    ),
    "publish_assignment": ActionPolicy(
        action="publish_assignment",
        label="Publicar tarea / crear borrador de tarea",
        risk="medium",
        requires_teacher_approval=True,
        requires_operator_token=True,
        real_write_allowed=True,
        default_dry_run=True,
        capability="publish_assignment",
        guardrails=[
            "Crear como borrador cuando el LMS lo permita.",
            "Validar título, puntos, fecha y rúbrica antes de ejecutar.",
            "Nunca usar contraseña personal del docente; solo API/token autorizado.",
        ],
    ),
    "send_announcement": ActionPolicy(
        action="send_announcement",
        label="Enviar aviso / anuncio académico",
        risk="medium",
        requires_teacher_approval=True,
        requires_operator_token=True,
        real_write_allowed=True,
        default_dry_run=True,
        capability="send_announcement",
        guardrails=[
            "Evitar mensajes sensibles o personalizados sin revisión.",
            "Preferir borrador/exportación si el canal institucional no está aprobado.",
        ],
    ),
    "update_grade": ActionPolicy(
        action="update_grade",
        label="Actualizar calificación",
        risk="high",
        requires_teacher_approval=True,
        requires_operator_token=True,
        real_write_allowed=True,
        default_dry_run=True,
        capability="update_grade",
        guardrails=[
            "Requiere evidencia de cálculo.",
            "No publicar nota final sin aprobación humana explícita.",
            "Registrar cálculo, actor y resultado de la API.",
        ],
    ),
    "approve_gradebook_policy": ActionPolicy(
        action="approve_gradebook_policy",
        label="Aprobar política de calificación",
        risk="high",
        requires_teacher_approval=True,
        requires_operator_token=True,
        real_write_allowed=False,
        default_dry_run=True,
        capability="none",
        guardrails=["Las ponderaciones deben sumar 100.", "Toda regla debe quedar visible al docente."],
    ),
}


def get_action_policy(action: str) -> dict[str, Any]:
    policy = ACTION_POLICIES.get(action)
    if not policy:
        return {
            "action": action,
            "label": "Acción desconocida",
            "risk": "unknown",
            "requires_teacher_approval": True,
            "requires_operator_token": True,
            "real_write_allowed": False,
            "default_dry_run": True,
            "capability": "unsupported",
            "guardrails": ["Bloqueada hasta definir política."],
        }
    return asdict(policy)


def enrich_payload_with_policy(action: str, connector: str, payload: dict[str, Any]) -> dict[str, Any]:
    policy = get_action_policy(action)
    capability_status = get_connector_capability(connector, policy.get("capability", "unsupported"))
    return {
        **payload,
        "_edupilot_policy": policy,
        "_connector_capability_status": capability_status,
        "_execution_gate": {
            "requires_teacher_approval": policy["requires_teacher_approval"],
            "requires_operator_token": policy["requires_operator_token"],
            "default_dry_run": policy["default_dry_run"],
            "risk": policy["risk"],
        },
    }


def preflight_action(action: str, connector: str, dry_run: bool) -> dict[str, Any]:
    connector = (connector or "no_lms").strip().lower()
    policy = get_action_policy(action)
    capability_status = get_connector_capability(connector, policy.get("capability", "unsupported"))
    blocking_reasons: list[str] = []

    if policy["risk"] == "unknown":
        blocking_reasons.append("Acción sin política definida.")
    if connector == "no_lms" and action != "export_teacher_pack":
        blocking_reasons.append("Modo sin LMS: esta acción está deshabilitada por diseño.")
    if not policy["real_write_allowed"] and not dry_run:
        blocking_reasons.append("La política no permite escritura real para esta acción.")
    if capability_status in {"unsupported", "unsupported_connector", "disabled_by_design"} and not dry_run:
        blocking_reasons.append(f"El conector {connector} no soporta la capacidad requerida.")

    return {
        "ok": not blocking_reasons,
        "action": action,
        "connector": connector,
        "dry_run": dry_run,
        "policy": policy,
        "capability_status": capability_status,
        "blocking_reasons": blocking_reasons,
    }
