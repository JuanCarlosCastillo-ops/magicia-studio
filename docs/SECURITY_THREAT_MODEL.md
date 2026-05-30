# Security threat model

## Activos protegidos

- Datos estudiantiles.
- Calificaciones.
- Credenciales LMS.
- Autoridad académica del docente.
- Registros de auditoría.

## Riesgos principales

1. Publicar una tarea incorrecta.
2. Enviar mensajes masivos erróneos.
3. Actualizar calificaciones sin aprobación.
4. Usar permisos excesivos.
5. Subir datos reales sin autorización.
6. Perder trazabilidad de cambios.

## Mitigaciones implementadas

- `EDUPILOT_DRY_RUN=true` por defecto.
- Aprobación humana por acción.
- Token de operador para escrituras.
- Políticas por tipo de acción.
- Auditoría en SQLite.
- Conectores configurables por `.env`.
- Exportación sin credenciales.

## Siguiente endurecimiento para producción

- Autenticación multiusuario real.
- Roles docentes/coordinador/admin.
- Postgres.
- Cifrado de secretos.
- Logs inmutables.
- Firma de aprobaciones.
- Backups.
