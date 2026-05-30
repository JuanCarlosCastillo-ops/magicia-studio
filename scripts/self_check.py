from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

os.environ.setdefault("DATABASE_PATH", "./data/self_check.sqlite3")
os.environ.setdefault("EDUPILOT_DRY_RUN", "true")
os.environ.setdefault("DEFAULT_LMS_CONNECTOR", "no_lms")
os.environ.setdefault("SECRET_KEY", "self-check-secret")

from app.agents import CourseFederationOrchestrator  # noqa: E402
from app.core.database import init_db  # noqa: E402
from app.core.security import hash_password, verify_password  # noqa: E402
from app.services import repository as repo  # noqa: E402
from app.services.exports import export_course_bundle  # noqa: E402
from app.services.quality import evaluate_course_quality  # noqa: E402

SYLLABUS = """Introducción al sistema eléctrico de potencia
Generación, transmisión y distribución
Flujo de potencia básico
Protecciones eléctricas
Confiabilidad y operación
Análisis de casos reales
"""


def main() -> None:
    init_db()
    user = repo.get_user_by_email("selfcheck@edupilot.local") or repo.create_user(
        email="selfcheck@edupilot.local",
        name="Docente Self Check",
        role="teacher",
        password_hash=hash_password("SelfCheck123!"),
        is_active=1,
    )
    assert verify_password("SelfCheck123!", user["password_hash"])
    course = repo.create_course(
        title="Demo MagicIA Studio v1.7.1",
        level="universidad",
        teacher_name=user["name"],
        weeks=8,
        syllabus=SYLLABUS,
        owner_user_id=user["id"],
        institution="Self Check University",
        visibility="institutional",
    )
    orchestrator = CourseFederationOrchestrator()
    for result in orchestrator.run(course):
        repo.create_artifact(course["id"], result.agent, result.title, result.payload, "needs_review" if result.requires_approval else "ready")
    quality = evaluate_course_quality(course["id"])
    export = export_course_bundle(course["id"])
    summary = {
        "course_id": course["id"],
        "version": "1.7.1",
        "auth": {"password_hash_verified": True, "roles_enabled": True},
        "quality": quality,
        "export": export,
        "pass": quality.get("readiness") == "activation_ready_no_lms" and export.get("ok") is True,
    }
    Path("SELF_CHECK_RESULT.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    if not summary["pass"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
