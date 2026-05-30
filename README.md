# MagicIA Studio

**Versión:** v1.7.1 — Professor Final Hotfix. Corrige visibilidad del modal de carga, favicon y detalles de experiencia inicial. Hotfix

MagicIA Studio es una web para profesores universitarios. Convierte sílabos, lecturas, PDFs, DOCX y apuntes en un paquete docente premium: plan maestro, guías de clase, guía de estudiante, tareas, rúbricas, avisos, plantilla de notas, reporte de calidad y documentos editables.

> El profesor enseña. MagicIA prepara, organiza, documenta y ahorra carga operativa.

## Qué trae esta versión

- Landing pública con marca MagicIA y mascota original Merlino.
- Flujo guiado para profesores: curso → materiales → estilo → generar → entrega.
- Carga de PDF, DOCX, TXT, MD y CSV.
- Uso del material cargado como contexto para los agentes.
- Vista de resultados en tarjetas, tablas y documentos; cero JSON crudo para el profesor.
- Exportación premium: DOCX, HTML, Markdown, CSV y ZIP final.
- Login, roles, permisos, auditoría y aprobaciones humanas.
- Notas oficiales y acciones LMS bloqueadas por defecto hasta credenciales, sandbox y autorización institucional.
- OpenAI opcional: si `OPENAI_API_KEY` está vacío, trabaja con plantillas locales; si se configura, queda preparada la capa de IA externa.

## Ejecutar en Windows PowerShell

Descarga el ZIP, ponlo en `C:\AGENTES` y ejecuta:

```powershell
cd C:\AGENTES
Expand-Archive -Path .\magicia_studio_v1_0.zip -DestinationPath . -Force
cd .\magicia_studio_v1_0
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force
.\start_windows.ps1
```

Abrir:

```text
http://127.0.0.1:8000
```

Usuarios demo:

```text
admin@edupilot.local / Admin12345!
coordinador@edupilot.local / Coord12345!
profesor@edupilot.local / Profe12345!
revisor@edupilot.local / Revisor12345!
```

## Ejecutar en Linux/Mac

```bash
cd magicia_studio_v1_0
cp .env.example .env
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
python scripts/init_db.py
python scripts/seed_demo.py
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

## Subir a GitHub

```powershell
cd C:\AGENTES\magicia_studio_v1_0

git init
git branch -M main
git add .
git commit -m "Publicar MagicIA Studio v1.7 Professor Final"

gh repo create magicia-studio --public --source=. --remote=origin --push
```

## Deploy en Render

Build command:

```bash
python -m pip install --upgrade pip && python -m pip install -e . && python scripts/init_db.py && python scripts/seed_demo.py
```

Start command:

```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

Variables mínimas:

```env
APP_NAME=MagicIA Studio
ENV=pilot
SECRET_KEY=pon-un-secreto-largo
EDUPILOT_DRY_RUN=true
DEFAULT_LMS_CONNECTOR=no_lms
DATABASE_PATH=/tmp/edupilot.sqlite3
INITIAL_ADMIN_EMAIL=admin@edupilot.local
INITIAL_ADMIN_PASSWORD=cambiar-esto
OPENAI_API_KEY=
OPENAI_MODEL=gpt-5.5
```

Para producción real no uses `/tmp` como base persistente. Cambia a Postgres o a almacenamiento persistente.

## Validación

```bash
python -m compileall app scripts tests
pytest -q
python scripts/self_check.py
```

Resultado esperado:

```text
14 passed
self_check.pass = true
quality.score = 100.0
version = 1.7.1
```

## Verdad operativa

Esta versión está lista para piloto público sin integración obligatoria. Los profesores pueden entrar, cargar materiales, generar paquetes y descargar entregables. Para notas oficiales o publicación en Moodle/Canvas/Classroom/Teams hacen falta credenciales, sandbox institucional, permisos y aprobación humana.
