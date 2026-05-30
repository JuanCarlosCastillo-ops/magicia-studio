# Validación v1.7.1 — MagicIA Studio

Fecha de corte: 2026-05-30.

## Pruebas ejecutadas

```bash
python -m compileall app scripts tests
pytest -q
python scripts/self_check.py
```

## Resultado esperado

```text
14 passed
self_check.pass = true
quality.score = 100.0
version = 1.7.1
readiness = activation_ready_no_lms
```

## Qué valida este corte

- La página principal es una experiencia docente, no una consola técnica.
- No hay JSON crudo ni `<pre>` visible en la interfaz principal.
- Login, roles, cursos, carga de materiales y generación de paquete funcionan en piloto local.
- El paquete exportado incluye DOCX, HTML, Markdown, CSV, guía semanal y reporte de calidad.
- Las acciones de notas y LMS siguen protegidas por aprobación humana.
