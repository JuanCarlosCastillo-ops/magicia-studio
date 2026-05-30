from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    app_name: str = os.getenv("APP_NAME", "MagicIA Studio")
    env: str = os.getenv("ENV", "dev")
    database_path: str = os.getenv("DATABASE_PATH", "./data/edupilot.sqlite3")
    secret_key: str = os.getenv("SECRET_KEY", "change-this-secret-before-deploy")
    operator_token: str = os.getenv("OPERATOR_TOKEN", "")
    access_token_expire_minutes: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "720"))
    dry_run: bool = os.getenv("EDUPILOT_DRY_RUN", "true").lower() in {"1", "true", "yes", "on"}

    initial_admin_email: str = os.getenv("INITIAL_ADMIN_EMAIL", "admin@edupilot.local")
    initial_admin_password: str = os.getenv("INITIAL_ADMIN_PASSWORD", "Admin12345!")
    initial_admin_name: str = os.getenv("INITIAL_ADMIN_NAME", "Admin MagicIA")

    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-5.5")

    default_lms_connector: str = os.getenv("DEFAULT_LMS_CONNECTOR", "no_lms")

    canvas_base_url: str = os.getenv("CANVAS_BASE_URL", "")
    canvas_access_token: str = os.getenv("CANVAS_ACCESS_TOKEN", "")

    moodle_base_url: str = os.getenv("MOODLE_BASE_URL", "")
    moodle_token: str = os.getenv("MOODLE_TOKEN", "")
    moodle_rest_format: str = os.getenv("MOODLE_REST_FORMAT", "json")
    moodle_assignment_create_function: str = os.getenv(
        "MOODLE_ASSIGNMENT_CREATE_FUNCTION", "local_edupilot_create_assignment"
    )
    moodle_grade_update_function: str = os.getenv("MOODLE_GRADE_UPDATE_FUNCTION", "mod_assign_save_grade")

    google_classroom_credentials_file: str = os.getenv("GOOGLE_CLASSROOM_CREDENTIALS_FILE", "")
    google_classroom_token_file: str = os.getenv("GOOGLE_CLASSROOM_TOKEN_FILE", "")

    ms_tenant_id: str = os.getenv("MS_TENANT_ID", "")
    ms_client_id: str = os.getenv("MS_CLIENT_ID", "")
    ms_client_secret: str = os.getenv("MS_CLIENT_SECRET", "")
    ms_graph_scope: str = os.getenv("MS_GRAPH_SCOPE", "https://graph.microsoft.com/.default")

    def ensure_storage_dir(self) -> None:
        db_path = Path(self.database_path)
        if db_path.parent:
            db_path.parent.mkdir(parents=True, exist_ok=True)


settings = Settings()
