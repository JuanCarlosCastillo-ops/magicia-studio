from fastapi.testclient import TestClient

from app.main import app


def test_homepage_is_professor_facing_not_technical_console():
    client = TestClient(app)
    response = client.get("/")
    assert response.status_code == 200
    html = response.text
    lower = html.lower()
    assert "<pre" not in lower
    assert "no como json" not in lower
    assert "course_bundle" not in lower
    assert "run-output" not in html
    assert "API técnica" not in html
    assert "Mock · simular LMS" not in html
    assert "Moodle · requiere" not in html
    assert "Suba su sílabo" in html
    assert "MagicIA" in html
    assert "Descargar ZIP docente" in html



def test_hidden_elements_are_really_hidden_and_favicon_exists():
    client = TestClient(app)
    css = client.get("/static/style.css")
    assert css.status_code == 200
    assert "[hidden]{display:none!important}" in css.text.replace(" ", "")

    favicon = client.get("/favicon.ico")
    assert favicon.status_code == 200
    assert "image/svg" in favicon.headers.get("content-type", "")
