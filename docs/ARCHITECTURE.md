# MagicIA Studio — Arquitectura

## Misión
Reducir el trabajo operativo docente sin quitarle al profesor el control académico. El sistema prepara, calcula, propone y ejecuta solo cuando existe aprobación humana.

## Capas

1. **Panel docente**
   - Crear curso desde sílabo.
   - Ejecutar federación de agentes.
   - Revisar cola de aprobación.
   - Ejecutar acciones LMS en modo seguro.

2. **Federación de agentes**
   - `PlanningAgent`: cronograma semanal.
   - `MaterialsAgent`: guías, outlines de diapositivas y práctica.
   - `AssessmentAgent`: tareas, rúbricas y puntos.
   - `GradingAgent`: política de notas y cálculo de promedios.
   - `MonitoringAgent`: reglas de alerta temprana.
   - `CommsAgent`: mensajes y avisos.
   - `AuditorAgent`: checklist de seguridad, privacidad y aprobación.

3. **Control Tower**
   - Artefactos en estado `needs_review`.
   - Aprobaciones explícitas por acción.
   - Registro de auditoría.
   - Ejecución LMS separada de la generación.

4. **Conectores LMS**
   - `mock`: simulación segura.
   - `canvas`: REST API.
   - `moodle`: REST Web Services configurables.
   - `classroom`: Google Classroom API.
   - `microsoft_graph`: Microsoft Graph Education.

## Principio crítico
No se suben notas finales, tareas o mensajes masivos sin aprobación. La IA no reemplaza la responsabilidad del profesor: elimina carga repetitiva y deja evidencia.
