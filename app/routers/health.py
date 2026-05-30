from __future__ import annotations

from fastapi import APIRouter

from app.core.config import settings
from app.services.capabilities import get_capabilities
from app.version import APP_CODENAME, APP_VERSION

router = APIRouter(prefix="/api", tags=["health"])


@router.get("/health")
def health() -> dict[str, object]:
    return {
        "ok": True,
        "app": settings.app_name,
        "version": APP_VERSION,
        "codename": APP_CODENAME,
        "env": settings.env,
        "dry_run": settings.dry_run,
        "default_lms_connector": settings.default_lms_connector,
        "ai_mode": "openai" if settings.openai_api_key else "local_templates",
    }


@router.get("/connectors")
def connectors() -> dict[str, object]:
    return {
        "available": list(get_capabilities().keys()),
        "configured": {
            "canvas": bool(settings.canvas_base_url and settings.canvas_access_token),
            "moodle": bool(settings.moodle_base_url and settings.moodle_token),
            "classroom": bool(settings.google_classroom_token_file),
            "microsoft_graph": bool(settings.ms_tenant_id and settings.ms_client_id and settings.ms_client_secret),
        },
        "safety_gate": "Real LMS writes require approval + operator token + EDUPILOT_DRY_RUN=false.",
    }
