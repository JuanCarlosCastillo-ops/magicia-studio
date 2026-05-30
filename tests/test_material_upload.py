from fastapi.testclient import TestClient

from app.core.database import init_db
from app.core.security import hash_password
from app.main import app
from app.services import repository as repo


def _seed_teacher() -> None:
    init_db()
    if not repo.get_user_by_email('profesor@edupilot.local'):
        repo.create_user('profesor@edupilot.local', 'Profesor Piloto', 'teacher', hash_password('Profe12345!'), 1)


def _login(client: TestClient) -> str:
    response = client.post('/api/auth/login', json={'email': 'profesor@edupilot.local', 'password': 'Profe12345!'})
    assert response.status_code == 200
    return response.json()['access_token']


def test_teacher_can_upload_text_source():
    _seed_teacher()
    client = TestClient(app)
    token = _login(client)
    headers = {'Authorization': f'Bearer {token}'}
    course = client.post('/api/courses', headers=headers, json={
        'title': 'Curso de prueba upload',
        'level': 'universidad',
        'teacher_name': 'Profesor',
        'weeks': 4,
        'syllabus': 'Tema 1\nTema 2\nTema 3',
        'institution': 'Universidad',
        'visibility': 'private',
    })
    assert course.status_code == 200
    course_id = course.json()['id']
    response = client.post(
        f'/api/courses/{course_id}/sources',
        headers=headers,
        files={'files': ('silabo.txt', b'Objetivo: analizar casos reales.\nUnidad 1: fundamento', 'text/plain')},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload['sources'][0]['status'] == 'extracted'
    assert payload['sources'][0]['chars'] > 10
