# Runbook de piloto

## Objetivo del piloto
Demostrar que MagicIA Studio reduce el trabajo operativo docente en planificación, creación de tareas, rúbricas, avisos y promedios.

## Semana 0 — Preparación
1. Seleccionar 1 profesor y 1 materia.
2. Trabajar con datos ficticios o curso de prueba.
3. Configurar `.env` con `EDUPILOT_DRY_RUN=true`.
4. Crear curso desde el sílabo.
5. Ejecutar federación.
6. Revisar artefactos y aprobaciones.

## Semana 1 — Operación controlada
1. Validar cronograma semanal.
2. Aprobar 2 tareas.
3. Ejecutar en `mock` o curso LMS sandbox.
4. Medir tiempo ahorrado.

## Semana 2 — Integración real limitada
1. Activar un conector real.
2. Mantener publicación en borrador.
3. Ejecutar solo tareas, no notas finales.
4. Revisar logs.

## Métricas
- Horas ahorradas por semana.
- Número de tareas creadas sin reescritura manual.
- Número de errores detectados antes de publicar.
- Tiempo de generación del plan completo.
- Satisfacción del docente.

## Criterio de éxito
El profesor puede tomar un sílabo y tener en menos de una sesión: plan semanal, tareas, rúbricas, avisos y cálculo de notas listo para revisar.
