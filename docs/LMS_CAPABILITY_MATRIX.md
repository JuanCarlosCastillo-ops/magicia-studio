# Matriz de capacidades LMS

| Conector | Mejor uso | Tareas | Avisos | Notas | Comentario |
|---|---|---:|---:|---:|---|
| No LMS | Primer piloto inmediato | Exportable | Copiar/pegar | Local/no publica | No requiere credenciales ni permisos |
| Mock | Demo de flujo LMS sin datos reales | Sí dry-run | Sí dry-run | Sí dry-run | No toca LMS real |
| Moodle | Instituciones con Moodle propio | Depende del Web Service | Depende/plugin/export | Depende | Muy común, pero cada sitio habilita funciones distintas |
| Canvas | Primer piloto real recomendado | Sí | Sí | Sí | API REST clara |
| Google Classroom | Colegios/Workspace | Sí como borrador | Sí como borrador | Sí con scopes | Requiere OAuth de docente/Workspace |
| Microsoft Graph | Teams/M365 Education | Sí como borrador | Export/Teams canal | Sí vía outcomes | Requiere Azure AD y permisos Education |

## Lectura técnica

- Modo No LMS: recomendado para probar valor con profesores antes de tocar datos reales.
- Moodle: preparar token de Web Services y confirmar funciones habilitadas por el administrador.
- Canvas: usar token/OAuth, probar primero en curso sandbox.
- Classroom: crear proyecto Google Cloud, OAuth consent, scopes de courseWork/submissions.
- Microsoft Graph: registrar app en Azure, permisos Education, revisar consentimiento de administrador.
