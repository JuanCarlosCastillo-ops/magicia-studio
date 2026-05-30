# Control Tower

La Control Tower es la capa que evita que el producto sea peligroso.

## Estados

- `draft`: artefacto generado.
- `needs_review`: requiere revisión docente.
- `pending`: acción en cola de aprobación.
- `approved`: docente/operador autorizó ejecución.
- `executed`: acción ejecutada o simulada.
- `blocked_by_policy`: política impidió la acción.
- `execution_failed`: el LMS/API rechazó la acción.

## Riesgos

| Acción | Riesgo | Compuerta |
|---|---|---|
| publish_assignment | medio | aprobación docente + token |
| send_announcement | medio | aprobación docente + token |
| update_grade | alto | aprobación docente + evidencia + token |
| approve_gradebook_policy | alto | revisión humana, no escritura LMS |

## Prohibiciones

- No usar credenciales personales del docente dentro del sistema.
- No hacer scraping de sesiones si existe API oficial.
- No publicar notas finales automáticamente.
- No cargar datos reales de estudiantes sin autorización institucional.
