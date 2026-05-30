# Stack técnico elegido

## Backend
- **FastAPI**: API rápida, clara y fácil de desplegar.
- **SQLite por defecto**: suficiente para demo/piloto local.
- **Postgres recomendado**: cuando el piloto pase a institución real.
- **httpx**: llamadas HTTP a LMS.
- **Pydantic**: validación de payloads.

## IA
- Modo local por plantillas determinísticas si no hay API key.
- OpenAI Responses API si existe `OPENAI_API_KEY`.
- Orquestador propio en esta versión para mantener trazabilidad, aprobación y control.

## Frontend
- HTML/CSS/JS sin framework para que sea fácil de ejecutar y modificar.
- PWA mínima con `manifest.json`.

## LMS
- Canvas REST API.
- Moodle REST Web Services configurable.
- Google Classroom API.
- Microsoft Graph Education.

## Por qué esta arquitectura
No se eligió automatización por navegador porque es frágil, insegura y difícil de auditar. El enfoque profesional es API oficial + aprobación humana + dry run + auditoría.
