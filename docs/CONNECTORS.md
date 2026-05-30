# Conectores LMS

## Modo seguro por defecto

`EDUPILOT_DRY_RUN=true` hace que todo se simule aunque existan credenciales.

Para ejecutar acciones reales:

1. Usar curso sandbox.
2. Configurar `.env`.
3. Crear curso y artefactos.
4. Aprobar cada acción.
5. Cambiar `EDUPILOT_DRY_RUN=false`.
6. Ejecutar `/api/lms/execute/{approval_id}`.

## Canvas

```env
DEFAULT_LMS_CONNECTOR=canvas
CANVAS_BASE_URL=https://your-school.instructure.com
CANVAS_ACCESS_TOKEN=...
```

Acciones preparadas:

- Crear tarea como no publicada/borrador operativo.
- Actualizar nota de entrega.
- Crear anuncio.

## Moodle

```env
DEFAULT_LMS_CONNECTOR=moodle
MOODLE_BASE_URL=https://your-moodle.edu
MOODLE_TOKEN=...
MOODLE_ASSIGNMENT_CREATE_FUNCTION=local_edupilot_create_assignment
MOODLE_GRADE_UPDATE_FUNCTION=mod_assign_save_grade
```

Moodle depende de las funciones externas habilitadas. Para piloto serio, pedir al administrador:

- Web Services habilitado.
- Token de servicio.
- Funciones externas permitidas.
- Curso sandbox.
- Plugin/local service si se requiere crear tareas.

## Google Classroom

```env
DEFAULT_LMS_CONNECTOR=classroom
GOOGLE_CLASSROOM_TOKEN_FILE=./secrets/classroom_token.json
```

Acciones preparadas:

- Crear `CourseWork` en `DRAFT`.
- Actualizar calificación en `StudentSubmission`.
- Crear anuncio en `DRAFT`.

## Microsoft Graph Education

```env
DEFAULT_LMS_CONNECTOR=microsoft_graph
MS_TENANT_ID=...
MS_CLIENT_ID=...
MS_CLIENT_SECRET=...
```

Acciones preparadas:

- Crear assignment en clase.
- Actualización de notas vía outcomes.
- Avisos en exportación/flujo Teams aprobado.
