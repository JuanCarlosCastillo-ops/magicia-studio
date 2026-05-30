# Deploy en Render — MagicIA Studio v1.7.1

## 1. Preparar repositorio

```bash
git init
git branch -M main
git add .
git commit -m "Publicar MagicIA Studio v1.7 Professor Final"
gh repo create magicia-studio --public --source=. --remote=origin --push
```

## 2. Crear Web Service en Render

Configurar:

```text
Language: Python
Build Command: python -m pip install --upgrade pip && python -m pip install -e . && python scripts/init_db.py && python scripts/seed_demo.py
Start Command: uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

## 3. Variables de entorno

```env
APP_NAME=MagicIA Studio
ENV=pilot
SECRET_KEY=GENERAR_UN_SECRETO_LARGO
EDUPILOT_DRY_RUN=true
DEFAULT_LMS_CONNECTOR=no_lms
DATABASE_PATH=/tmp/edupilot.sqlite3
INITIAL_ADMIN_EMAIL=admin@edupilot.local
INITIAL_ADMIN_PASSWORD=CAMBIAR_ANTES_DE_PUBLICAR
OPENAI_API_KEY=
OPENAI_MODEL=gpt-5.5
```

## 4. Persistencia

SQLite sobre `/tmp` sirve para demo, pero no para piloto serio con profesores reales. Para piloto real usar Postgres administrado, disco persistente o backup automatizado.

## 5. Después del deploy

Abrir:

```text
https://TU-SERVICIO.onrender.com
```

Entrar con usuario demo o admin inicial y cambiar claves antes de compartir públicamente.
