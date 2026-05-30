from app.agents import CourseFederationOrchestrator


def test_orchestrator_generates_core_artifacts():
    course = {
        "id": "course_demo",
        "title": "Curso Demo",
        "level": "universidad",
        "teacher_name": "Docente",
        "weeks": 4,
        "syllabus": "Tema A\nTema B",
    }
    results = CourseFederationOrchestrator().run(course)
    names = {result.agent for result in results}
    assert "planning_agent" in names
    assert "assessment_agent" in names
    assert "document_studio_agent" in names
    assert "self_review_agent" in names
    assert "grading_agent" in names
    assert "lms_ops_agent" in names
    assert "roi_agent" in names
    assessment = next(result for result in results if result.agent == "assessment_agent")
    assert len(assessment.payload["assignments"]) == 3


def test_document_studio_generates_pack_for_each_week():
    course = {
        "id": "course_demo",
        "title": "Curso Demo",
        "level": "universidad",
        "teacher_name": "Docente",
        "weeks": 3,
        "syllabus": "Tema A\nTema B\nTema C",
    }
    results = CourseFederationOrchestrator().run(course)
    studio = next(result for result in results if result.agent == "document_studio_agent")
    assert len(studio.payload["lesson_packs"]) == 3
    assert studio.payload["internal_review"]["score"] >= 90
