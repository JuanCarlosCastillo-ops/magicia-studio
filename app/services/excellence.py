from __future__ import annotations

from typing import Any

REQUIRED_PACK_KEYS = {"teacher_guide", "student_handout", "slide_outline", "quiz", "copy_ready_announcement"}
FORBIDDEN_PLACEHOLDERS = ("lorem ipsum", "pendiente", "xxx", "tbd", "[", "]")


def score_text(value: str) -> int:
    text = value.strip()
    score = 0
    if len(text) >= 40:
        score += 20
    if any(token in text.lower() for token in ("evidencia", "aplica", "justifica", "criterio", "caso")):
        score += 25
    if any(token in text.lower() for token in ("estudiante", "docente", "aprendizaje", "semana")):
        score += 15
    if not any(bad in text.lower() for bad in FORBIDDEN_PLACEHOLDERS):
        score += 20
    if "." in text or ";" in text:
        score += 20
    return min(score, 100)


def evaluate_lesson_pack(pack: dict[str, Any]) -> dict[str, Any]:
    missing = sorted(REQUIRED_PACK_KEYS - set(pack))
    slide_count = len(pack.get("slide_outline", []))
    quiz_count = len(pack.get("quiz", []))
    guide = pack.get("teacher_guide", {})
    handout = pack.get("student_handout", {})
    texts = [
        guide.get("purpose", ""),
        guide.get("learning_outcome", ""),
        handout.get("why_it_matters", ""),
        pack.get("copy_ready_announcement", ""),
    ]
    text_score = round(sum(score_text(t) for t in texts) / max(1, len(texts)), 1)
    checks = {
        "complete_structure": not missing,
        "slides_at_least_10": slide_count >= 10,
        "quiz_at_least_3": quiz_count >= 3,
        "has_teacher_script": len(guide.get("class_script", [])) >= 4,
        "text_quality": text_score >= 75,
    }
    score = round(100 * sum(1 for v in checks.values() if v) / len(checks), 1)
    return {
        "week": pack.get("week"),
        "topic": pack.get("topic"),
        "score": score,
        "checks": checks,
        "missing": missing,
        "recommendation": "approved_for_teacher_review" if score >= 90 else "revise_before_demo",
    }


def evaluate_document_studio_payload(payload: dict[str, Any]) -> dict[str, Any]:
    packs = payload.get("lesson_packs", [])
    evaluations = [evaluate_lesson_pack(pack) for pack in packs]
    avg = round(sum(e["score"] for e in evaluations) / max(1, len(evaluations)), 1)
    weak = [e for e in evaluations if e["score"] < 90]
    return {
        "score": avg,
        "packs": len(packs),
        "weak_packs": weak,
        "readiness": "teacher_demo_ready" if packs and avg >= 90 and not weak else "needs_revision",
    }
