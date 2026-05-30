from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


from app.agents import CourseFederationOrchestrator
from app.core.database import init_db
from app.core.security import hash_password
from app.services import repository as repo
from app.services.audit import log_event

DEMO_USERS = [
    ("admin@edupilot.local", "Admin MagicIA", "admin", "Admin12345!"),
    ("coordinador@edupilot.local", "Coordinador Académico", "coordinator", "Coord12345!"),
    ("profesor@edupilot.local", "Profesor Piloto", "teacher", "Profe12345!"),
    ("revisor@edupilot.local", "Revisor Académico", "reviewer", "Revisor12345!"),
]

SYLLABUS = """Introducción al sistema eléctrico de potencia
Generación, transmisión y distribución
Flujo de potencia básico
Protecciones eléctricas
Confiabilidad y operación
Análisis de casos reales
Proyecto aplicado con datos eléctricos
Presentación final y retroalimentación"""


def ensure_user(email: str, name: str, role: str, password: str) -> dict:
    user = repo.get_user_by_email(email)
    if user:
        return user
    return repo.create_user(email=email, name=name, role=role, password_hash=hash_password(password), is_active=1)


if __name__ == "__main__":
    init_db()
    users = {email: ensure_user(email, name, role, password) for email, name, role, password in DEMO_USERS}
    teacher = users["profesor@edupilot.local"]
    courses = repo.list_courses_for_user(teacher)
    if not courses:
        course = repo.create_course(
            title="Sistemas Eléctricos de Potencia I",
            level="universidad",
            teacher_name=teacher["name"],
            weeks=8,
            syllabus=SYLLABUS,
            owner_user_id=teacher["id"],
            institution="Universidad Piloto",
            visibility="institutional",
            status="draft",
        )
        for result in CourseFederationOrchestrator().run(course):
            repo.create_artifact(course["id"], result.agent, result.title, result.payload, status="ready")
        repo.update_course_status(course["id"], "generated")
        log_event("seed", "demo.course_generated", "course", course["id"], {"title": course["title"]})
    repo.create_lms_connection(teacher["id"], "no_lms", "Piloto sin LMS", "", False, "disabled")
    print("Demo ready")
    print("Usuarios demo:")
    for email, _, _, password in DEMO_USERS:
        print(f"- {email} / {password}")