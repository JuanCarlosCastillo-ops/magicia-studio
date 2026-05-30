from pathlib import Path

from app.agents import CourseFederationOrchestrator
from app.services import repository as repo
from app.services.exports import export_course_bundle


def test_export_generates_teacher_pack(tmp_path, monkeypatch):
    from app.core.config import settings
    from app.core.database import init_db
    import app.services.exports as exports

    object.__setattr__(settings, "database_path", str(tmp_path / "db.sqlite3"))
    monkeypatch.setattr(exports, "EXPORT_ROOT", tmp_path / "exports")
    init_db()
    course = repo.create_course("Curso Demo", "universidad", "Docente", 3, "Tema A\nTema B\nTema C")
    for result in CourseFederationOrchestrator().run(course):
        repo.create_artifact(course["id"], result.agent, result.title, result.payload)
    output = export_course_bundle(course["id"])
    assert output["ok"] is True
    folder = Path(output["folder"])
    assert (folder / "TEACHER_PACK.md").exists()
    assert (folder / "ASSIGNMENTS_AND_RUBRICS.md").exists()
    assert (folder / "QUALITY_REPORT.md").exists()
    assert (folder / "TEACHER_PACK.html").exists()
    assert (folder / "ASSIGNMENTS_AND_RUBRICS.html").exists()
    assert output.get("zip_file")
    assert Path(output["zip_file"]).exists()
    assert (folder / "lesson_packs").exists()
