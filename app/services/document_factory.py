from __future__ import annotations

from typing import Any


def markdown_table(headers: list[str], rows: list[list[Any]]) -> str:
    head = "| " + " | ".join(headers) + " |"
    sep = "| " + " | ".join(["---"] * len(headers)) + " |"
    body = ["| " + " | ".join(str(cell).replace("\n", "<br>") for cell in row) + " |" for row in rows]
    return "\n".join([head, sep, *body])


def _discipline_frame(course: dict[str, Any], topic: str) -> dict[str, str]:
    title = (course.get("title") or "Curso").lower()
    if any(key in title for key in ("eléctr", "potencia", "energ", "automat", "control")):
        return {
            "case": f"microcaso técnico de operación, diseño o diagnóstico relacionado con {topic}",
            "evidence": "datos, supuestos eléctricos, procedimiento verificable, resultado y decisión técnica",
            "professional": "un ingeniero debe defender el cálculo, la decisión y el riesgo residual",
        }
    if any(key in title for key in ("salud", "nutric", "bio", "clín")):
        return {
            "case": f"caso aplicado con paciente, contexto o escenario profesional relacionado con {topic}",
            "evidence": "criterio clínico, evidencia, justificación y recomendación responsable",
            "professional": "un profesional debe explicar el criterio sin simplificar en exceso",
        }
    if any(key in title for key in ("derecho", "ley", "juríd")):
        return {
            "case": f"caso de análisis normativo o argumentativo relacionado con {topic}",
            "evidence": "hechos, norma aplicable, razonamiento y conclusión defendible",
            "professional": "la respuesta debe sostenerse con argumentación ordenada",
        }
    return {
        "case": f"caso profesional realista relacionado con {topic}",
        "evidence": "concepto, ejemplo, procedimiento, evidencia y conclusión",
        "professional": "un profesional debe justificar lo que afirma, no solo repetir conceptos",
    }


def lesson_pack_for_week(course: dict[str, Any], plan_item: dict[str, Any]) -> dict[str, Any]:
    topic = plan_item["topic"]
    week = plan_item["week"]
    outcome = plan_item["learning_outcome"]
    essential_question = plan_item.get("essential_question", f"¿Cómo aplicar {topic}?")
    frame = _discipline_frame(course, topic)

    teacher_guide = {
        "title": f"Guía docente · Semana {week}: {topic}",
        "purpose": (
            f"Convertir {topic.lower()} en una experiencia de clase clara, aplicada y medible. "
            "La meta no es cubrir diapositivas: es provocar comprensión, práctica y evidencia visible."
        ),
        "learning_outcome": outcome,
        "opening_hook": (
            f"Inicie con un dilema breve: dos estudiantes llegan a conclusiones distintas sobre {topic.lower()}. "
            "¿Cuál respuesta es defendible y qué evidencia falta para decidir?"
        ),
        "before_class": [
            "Revise la pregunta esencial y marque qué evidencia mínima espera al final de la clase.",
            f"Prepare un {frame['case']} con datos simples y una decisión final.",
            "Tenga una respuesta modelo de 8-10 líneas para mostrar el estándar esperado.",
            "Defina una pregunta difícil, una pregunta de rescate y una pregunta de cierre.",
        ],
        "class_script": plan_item.get("class_flow", []),
        "teacher_questions": [
            f"¿Qué evidencia convierte una respuesta sobre {topic.lower()} en una respuesta profesional?",
            "¿Qué dato sería peligroso asumir sin verificar?",
            "¿Dónde suele equivocarse un estudiante cuando intenta aplicar este tema?",
            "¿Cómo explicarías la decisión a alguien que no vio el procedimiento?",
        ],
        "common_mistakes": [
            "Responder con definición pero sin aplicación verificable.",
            "Saltar de datos a conclusión sin explicar el criterio usado.",
            "Confundir procedimiento con razonamiento: calcular no siempre significa decidir bien.",
            "No declarar supuestos, límites o incertidumbre.",
        ],
        "excellence_standard": (
            f"Una respuesta excelente debe incluir {frame['evidence']}. "
            f"El estándar profesional es: {frame['professional']}."
        ),
        "teacher_close": "Cierre con una comparación entre respuesta aceptable y respuesta excelente. El estudiante debe ver la diferencia.",
    }

    student_handout = {
        "title": f"Guía del estudiante · Semana {week}: {topic}",
        "why_it_matters": (
            f"Este tema importa porque permite tomar decisiones más ordenadas y defendibles sobre {topic.lower()}. "
            "En la vida profesional no basta con recordar conceptos; hay que aplicarlos con criterio."
        ),
        "key_ideas": [
            f"Qué significa {topic} en lenguaje operativo.",
            "Qué datos o evidencias se necesitan antes de responder.",
            "Qué pasos permiten pasar de concepto a decisión.",
            "Qué errores hacen que una respuesta parezca correcta pero sea débil.",
        ],
        "worked_example": {
            "context": f"Caso breve: {frame['case']} en {course['title']}.",
            "steps": [
                "Leer el caso y subrayar datos, restricciones y supuestos.",
                "Identificar qué concepto del tema se debe usar.",
                "Resolver con pasos visibles y lenguaje claro.",
                "Verificar si el resultado responde realmente a la pregunta.",
                "Escribir una conclusión profesional de 4-6 líneas.",
            ],
            "reflection": "¿Qué evidencia haría más fuerte tu respuesta y qué riesgo queda si no la tienes?",
        },
        "practice": [
            "Resuelve una variante del caso con un dato cambiado.",
            "Compara dos respuestas y marca cuál tiene mejor evidencia.",
            "Escribe una conclusión profesional de máximo 80 palabras.",
            "Entrega una pregunta que todavía te genere duda real.",
        ],
    }

    slide_outline = [
        {"slide": 1, "title": f"Semana {week}: {topic}", "purpose": "Abrir con promesa clara: qué dominarán al terminar."},
        {"slide": 2, "title": "Dilema inicial", "purpose": teacher_guide["opening_hook"]},
        {"slide": 3, "title": "Pregunta esencial", "purpose": essential_question},
        {"slide": 4, "title": "Mapa mental del tema", "purpose": "Conceptos, relación entre ideas y camino de aplicación."},
        {"slide": 5, "title": "Concepto central", "purpose": "Definición operativa con una frase memorable."},
        {"slide": 6, "title": "Procedimiento aplicado", "purpose": "Pasos visibles para resolver sin perder criterio."},
        {"slide": 7, "title": "Ejemplo trabajado", "purpose": "Datos, método, resultado, validación y decisión."},
        {"slide": 8, "title": "Error frecuente", "purpose": "Mostrar una respuesta débil y cómo mejorarla."},
        {"slide": 9, "title": "Actividad guiada", "purpose": "El estudiante produce evidencia, no solo escucha."},
        {"slide": 10, "title": "Discusión profesional", "purpose": "Comparar criterios, defender decisiones y revisar supuestos."},
        {"slide": 11, "title": "Mini evaluación", "purpose": "Tres preguntas cortas: concepto, aplicación, reflexión."},
        {"slide": 12, "title": "Cierre de excelencia", "purpose": "Qué debe quedar claro y cómo se verá en la tarea."},
    ]

    quiz = [
        {"type": "conceptual", "question": f"Explica {topic} en una frase técnica y una frase simple.", "answer_key": "Debe distinguir concepto central, aplicación y límite."},
        {"type": "application", "question": f"Plantea un caso donde {topic.lower()} cambie una decisión profesional.", "answer_key": "Debe incluir contexto, evidencia, criterio y decisión."},
        {"type": "error-detection", "question": "Identifica un supuesto peligroso en una respuesta incompleta.", "answer_key": "Debe señalar qué dato falta y cómo afectaría la conclusión."},
        {"type": "reflection", "question": "¿Qué harías diferente si tuvieras que explicarlo a una persona no experta?", "answer_key": "Debe traducir sin perder precisión técnica."},
    ]

    return {
        "week": week,
        "topic": topic,
        "teacher_guide": teacher_guide,
        "student_handout": student_handout,
        "slide_outline": slide_outline,
        "quiz": quiz,
        "copy_ready_announcement": (
            f"Semana {week}: trabajaremos {topic}. Objetivo: {outcome} "
            "Lleguen con una duda concreta; al cierre entregarán una evidencia breve de aprendizaje."
        ),
    }


def render_lesson_pack_markdown(pack: dict[str, Any]) -> str:
    guide = pack["teacher_guide"]
    handout = pack["student_handout"]
    slides = pack["slide_outline"]
    quiz = pack["quiz"]
    script_rows = [
        [item.get("minute", ""), item.get("phase", ""), item.get("teacher_action", ""), item.get("student_action", "")]
        for item in guide.get("class_script", [])
    ]
    slide_rows = [[s["slide"], s["title"], s["purpose"]] for s in slides]
    quiz_rows = [[q["type"], q["question"], q["answer_key"]] for q in quiz]

    return f"""# {guide['title']}

## Resultado de aprendizaje
{guide['learning_outcome']}

## Apertura didáctica
{guide.get('opening_hook', '')}

## Propósito docente
{guide['purpose']}

## Antes de clase
{chr(10).join('- ' + item for item in guide['before_class'])}

## Guion de clase
{markdown_table(['Minuto', 'Fase', 'Acción docente', 'Acción estudiante'], script_rows)}

## Preguntas potentes del docente
{chr(10).join('- ' + item for item in guide['teacher_questions'])}

## Errores comunes a vigilar
{chr(10).join('- ' + item for item in guide['common_mistakes'])}

## Estándar de excelencia
{guide['excellence_standard']}

## Guía del estudiante
**Por qué importa:** {handout['why_it_matters']}

### Ideas clave
{chr(10).join('- ' + item for item in handout['key_ideas'])}

### Ejemplo trabajado
**Contexto:** {handout['worked_example']['context']}

{chr(10).join(str(i+1) + '. ' + item for i, item in enumerate(handout['worked_example']['steps']))}

**Reflexión:** {handout['worked_example']['reflection']}

### Práctica
{chr(10).join('- ' + item for item in handout['practice'])}

## Esquema de diapositivas
{markdown_table(['#', 'Título', 'Propósito'], slide_rows)}

## Mini evaluación
{markdown_table(['Tipo', 'Pregunta', 'Clave de respuesta'], quiz_rows)}

## Aviso listo para copiar
> {pack['copy_ready_announcement']}
"""
