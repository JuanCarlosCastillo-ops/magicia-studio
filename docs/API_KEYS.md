# Credenciales y variables

## Instalación local

```bash
cp .env.example .env
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -e ".[dev]"
uvicorn app.main:app --reload
```

Abre:

```text
http://127.0.0.1:8000
http://127.0.0.1:8000/docs
```

## Token de operador
Define:

```env
OPERATOR_TOKEN=un-token-largo
```

En el panel, pega ese token antes de crear cursos, ejecutar agentes o aprobar.

## Activación real LMS
Mantén `EDUPILOT_DRY_RUN=true` hasta validar todo. Solo usar `false` en sandbox o piloto autorizado.
