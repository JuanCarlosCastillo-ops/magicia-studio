from app.agents import CourseFederationOrchestrator
from app.services import repository as repo
from app.services.quality import evaluate_course_quality


def test_quality_evaluation_for_generated_course(tmp_path, monkeypatch):
    from app.core.config import settings
    from app.core.database import init_db

    object.__setattr__(settings, "database_path", str(tmp_path / "db.sqlite3"))
    init_db()
    course = repo.create_course("Curso Demo", "universidad", "Docente", 4, "Tema A\nTema B")
    for result in CourseFederationOrchestrator().run(course):
        repo.create_artifact(course["id"], result.agent, result.title, result.payload)
    quality = evaluate_course_quality(course["id"])
    assert quality["score"] >= 90
    assert quality["readiness"] == "activation_ready_no_lms"
    assert quality["document_studio_review"]["score"] >= 90
