from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

STOP_PREFIXES = (
    "unidad", "tema", "capitulo", "capítulo", "semana", "bloque", "modulo", "módulo",
    "contenido", "objetivo", "resultado", "competencia",
)

BLOOM_VERBS = [
    "identifica", "explica", "aplica", "analiza", "compara", "justifica", "diseña", "evalúa"
]

@dataclass(frozen=True)
class SyllabusProfile:
    raw_topics: list[str]
    normalized_topics: list[str]
    competencies: list[str]
    warnings: list[str]


def _clean_line(line: str) -> str:
    line = re.sub(r"^[\s\-•*#>\d.)]+", "", line.strip())
    line = re.sub(r"\s+", " ", line)
    return line.strip(" ;:.-")


def _normalize_topic(line: str) -> str:
    cleaned = _clean_line(line)
    # Remove common labels but keep the academic meaning.
    cleaned = re.sub(r"^(unidad|tema|cap[ií]tulo|semana|bloque|m[oó]dulo)\s*\d*\s*[:.-]?\s*", "", cleaned, flags=re.I)
    if not cleaned:
        return "Fundamento académico del curso"
    return cleaned[:140]


def parse_syllabus(syllabus: str, weeks: int) -> SyllabusProfile:
    lines = [_clean_line(line) for line in syllabus.splitlines()]
    lines = [line for line in lines if len(line) >= 4]

    raw_topics: list[str] = []
    competencies: list[str] = []
    warnings: list[str] = []
    for line in lines:
        low = line.lower()
        if any(key in low for key in ("competencia", "resultado", "objetivo", "learning outcome")):
            competencies.append(line)
        elif len(line.split()) <= 22:
            raw_topics.append(line)

    if not raw_topics:
        raw_topics = lines[: max(1, min(weeks, 12))]
    if not raw_topics:
        raw_topics = [
            "Introducción y propósito del curso",
            "Fundamentos conceptuales",
            "Métodos de análisis",
            "Aplicación práctica",
            "Evaluación y mejora",
        ]
        warnings.append("El sílabo no tenía temas legibles; se usó una estructura base editable.")

    normalized: list[str] = []
    seen = set()
    for item in raw_topics:
        topic = _normalize_topic(item)
        key = topic.lower()
        if key not in seen:
            normalized.append(topic)
            seen.add(key)

    if len(normalized) < max(3, min(weeks, 6)):
        warnings.append("El sílabo tiene pocos temas; el sistema repetirá y profundizará por niveles.")

    if not competencies:
        competencies = [
            "Explicar conceptos clave con lenguaje técnico claro.",
            "Aplicar procedimientos a casos reales o simulados.",
            "Justificar decisiones con evidencia, criterio y orden.",
        ]

    return SyllabusProfile(raw_topics=raw_topics, normalized_topics=normalized, competencies=competencies[:8], warnings=warnings)


def topic_for_week(topics: list[str], week: int) -> str:
    if not topics:
        return "Tema integrador del curso"
    # Progressively revisit topics at a deeper level if weeks > topics.
    base = topics[(week - 1) % len(topics)]
    cycle = (week - 1) // len(topics)
    if cycle == 0:
        return base
    if cycle == 1:
        return f"Aplicación y análisis de {base}"
    return f"Integración, evaluación y mejora de {base}"


def bloom_outcome(topic: str, week: int, level: str = "universidad") -> str:
    verb = BLOOM_VERBS[min(len(BLOOM_VERBS)-1, 1 + ((week - 1) % (len(BLOOM_VERBS)-1)))]
    audience = "el estudiante" if level.lower() in {"universidad", "instituto", "colegio"} else "la persona participante"
    return f"Al finalizar la semana, {audience} {verb} {topic.lower()} mediante evidencia clara, práctica guiada y reflexión breve."


def build_week_structure(topic: str, week: int, level: str) -> dict[str, Any]:
    return {
        "week": week,
        "topic": topic,
        "learning_outcome": bloom_outcome(topic, week, level),
        "essential_question": f"¿Cómo se reconoce, aplica y justifica {topic.lower()} en un caso real?",
        "class_flow": [
            {"minute": "0-10", "phase": "Activación", "teacher_action": "Presenta problema breve y conecta con conocimiento previo.", "student_action": "Responde diagnóstico rápido."},
            {"minute": "10-30", "phase": "Microclase", "teacher_action": "Explica concepto central con ejemplo trabajado.", "student_action": "Toma notas guiadas y pregunta dudas."},
            {"minute": "30-65", "phase": "Aplicación", "teacher_action": "Acompaña un caso práctico con pasos visibles.", "student_action": "Resuelve en parejas o individualmente."},
            {"minute": "65-80", "phase": "Discusión", "teacher_action": "Compara estrategias y corrige errores típicos.", "student_action": "Justifica procedimiento y resultado."},
            {"minute": "80-90", "phase": "Cierre", "teacher_action": "Resume criterio de calidad y deja evidencia corta.", "student_action": "Entrega ticket de salida."},
        ],
        "evidence_of_learning": [
            "Ticket de salida de 3 preguntas.",
            "Ejercicio aplicado con procedimiento visible.",
            "Reflexión técnica corta: qué haría distinto y por qué.",
        ],
        "teacher_load_removed": [
            "secuencia didáctica", "resultado medible", "actividad de clase", "evidencia de aprendizaje"
        ],
    }
