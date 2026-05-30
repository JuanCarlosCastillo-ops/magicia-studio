from __future__ import annotations

from typing import Any

CONNECTOR_CAPABILITY_MATRIX: dict[str, dict[str, Any]] = {
    "no_lms": {
        "label": "Sin LMS / uso inmediato docente",
        "auth": "ninguna; genera paquetes locales exportables",
        "best_for": "primeros pilotos con profesores sin esperar permisos de Moodle/Canvas/Google/Teams",
        "capabilities": {
            "export_teacher_pack": "supported",
            "publish_assignment": "disabled_by_design",
            "send_announcement": "copy_ready_export",
            "update_grade": "disabled_by_design",
            "fetch_submissions": "not_applicable",
            "create_coursework_draft": "disabled_by_design",
        },
        "notes": [
            "Ideal para entregar valor desde el día uno.",
            "No toca datos reales de estudiantes ni plataformas institucionales.",
            "El profesor copia/usa/exporta materiales bajo su propio criterio."
        ],
    },
    "mock": {
        "label": "Mock / demo seguro",
        "auth": "ninguna; simulación local",
        "best_for": "demos de flujo LMS sin datos reales",
        "capabilities": {
            "export_teacher_pack": "supported",
            "publish_assignment": "supported_dry_run",
            "send_announcement": "supported_dry_run",
            "update_grade": "supported_dry_run",
            "fetch_submissions": "planned",
            "create_coursework_draft": "supported_dry_run",
        },
        "notes": ["No toca ningún LMS real.", "Ideal para vender y validar con docentes."],
    },
    "moodle": {
        "label": "Moodle REST Web Services",
        "auth": "token de servicio habilitado por administrador",
        "best_for": "universidades/colegios que ya usan Moodle y pueden habilitar Web Services",
        "capabilities": {
            "export_teacher_pack": "supported",
            "publish_assignment": "site_dependent",
            "send_announcement": "site_dependent_or_export",
            "update_grade": "site_dependent",
            "fetch_submissions": "site_dependent",
            "create_coursework_draft": "site_dependent",
        },
        "notes": [
            "Moodle expone funciones externas, pero cada institución decide qué funciones habilita.",
            "Para creación de tareas conviene un plugin/local service `local_edupilot_create_assignment`.",
        ],
    },
    "canvas": {
        "label": "Canvas LMS REST API",
        "auth": "access token/OAuth institucional",
        "best_for": "instituciones con Canvas y sandbox de curso",
        "capabilities": {
            "export_teacher_pack": "supported",
            "publish_assignment": "supported",
            "send_announcement": "supported",
            "update_grade": "supported",
            "fetch_submissions": "supported",
            "create_coursework_draft": "supported",
        },
        "notes": ["Buen primer conector real por claridad de API REST."],
    },
    "classroom": {
        "label": "Google Classroom API",
        "auth": "OAuth de docente / Google Workspace for Education",
        "best_for": "colegios o programas que ya trabajan en Google Classroom",
        "capabilities": {
            "export_teacher_pack": "supported",
            "publish_assignment": "supported_as_draft",
            "send_announcement": "supported_as_draft",
            "update_grade": "supported_with_scopes",
            "fetch_submissions": "supported_with_scopes",
            "create_coursework_draft": "supported",
        },
        "notes": ["Requiere scopes correctos y consentimiento OAuth.", "Las acciones se crean en DRAFT por defecto."],
    },
    "microsoft_graph": {
        "label": "Microsoft Graph Education / Teams",
        "auth": "Azure AD app + permisos Education",
        "best_for": "instituciones con Microsoft 365 Education y Teams",
        "capabilities": {
            "export_teacher_pack": "supported",
            "publish_assignment": "supported_as_draft",
            "send_announcement": "export_or_teams_channel_planned",
            "update_grade": "supported_with_outcomes",
            "fetch_submissions": "supported",
            "create_coursework_draft": "supported",
        },
        "notes": ["Potente, pero requiere configuración institucional de Azure/Graph."],
    },
}


def get_capabilities() -> dict[str, dict[str, Any]]:
    return CONNECTOR_CAPABILITY_MATRIX


def get_connector_capability(connector: str, capability: str) -> str:
    matrix = CONNECTOR_CAPABILITY_MATRIX.get((connector or "no_lms").strip().lower())
    if not matrix:
        return "unsupported_connector"
    return matrix["capabilities"].get(capability, "unsupported")


def is_real_write_supported(connector: str, capability: str) -> bool:
    status = get_connector_capability(connector, capability)
    return status in {"supported", "supported_as_draft", "supported_with_scopes", "site_dependent"}
