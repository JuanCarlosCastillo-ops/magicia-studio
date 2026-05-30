from __future__ import annotations

import csv
import html
import json
import zipfile
from pathlib import Path
from typing import Any

from app.core.database import utcnow
from app.services import repository as repo
from app.services.document_factory import render_lesson_pack_markdown, markdown_table
from app.services.quality import evaluate_course_quality

EXPORT_ROOT = Path("exports")


def _safe_name(value: str) -> str:
    cleaned = "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in value.lower()).strip("_")
    return (cleaned or "magicia_course")[:80]


def _artifact_payload(artifacts: list[dict[str, Any]], kind: str) -> dict[str, Any]:
    for artifact in artifacts:
        if artifact["kind"] == kind:
            return artifact.get("payload", {})
    return {}


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.strip() + "\n", encoding="utf-8")


def _esc(value: Any) -> str:
    return html.escape(str(value if value is not None else ""))



def _human_readiness(value: Any) -> str:
    mapping = {
        "activation_ready_no_lms": "Listo para piloto docente sin integración obligatoria",
        "teacher_demo_ready": "Listo para demo docente",
        "needs_work": "Requiere ajustes antes de compartir",
    }
    return mapping.get(str(value), str(value if value is not None else ""))


def _ul(items: list[Any]) -> str:
    if not items:
        return "<p class='muted'>Sin elementos registrados.</p>"
    return "<ul>" + "".join(f"<li>{_esc(item)}</li>" for item in items) + "</ul>"


def _table(headers: list[str], rows: list[list[Any]]) -> str:
    head = "".join(f"<th>{_esc(h)}</th>" for h in headers)
    body = "".join("<tr>" + "".join(f"<td>{_esc(cell)}</td>" for cell in row) + "</tr>" for row in rows)
    return f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"


def _html_page(title: str, subtitle: str, body: str) -> str:
    return f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>{_esc(title)}</title>
<style>
:root {{ --ink:#162033; --muted:#64748b; --line:#d8e0ea; --soft:#f6f8fb; --brand:#0f5f78; --gold:#b88a24; }}
* {{ box-sizing: border-box; }}
body {{ margin:0; color:var(--ink); font-family: ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; background:#fff; line-height:1.55; }}
.page {{ max-width: 1060px; margin: 0 auto; padding: 48px 34px 72px; }}
.cover {{ border:1px solid var(--line); border-radius:28px; padding:34px; margin-bottom:28px; background:linear-gradient(135deg,#f9fbfd,#eef7fb); }}
.eyebrow {{ color:var(--brand); letter-spacing:.16em; text-transform:uppercase; font-weight:800; font-size:12px; }}
h1 {{ font-size:44px; line-height:1; margin:12px 0 12px; letter-spacing:-.04em; }}
h2 {{ margin-top:34px; font-size:26px; letter-spacing:-.03em; border-bottom:1px solid var(--line); padding-bottom:8px; }}
h3 {{ margin-top:22px; color:#1f3d5a; }}
.subtitle, .muted {{ color:var(--muted); }}
.badge {{ display:inline-block; border:1px solid #bfdce7; background:#e8f7fb; color:#0f5f78; padding:7px 11px; border-radius:999px; font-weight:700; margin:4px 6px 4px 0; }}
.card {{ border:1px solid var(--line); border-radius:20px; padding:18px; background:#fff; margin:14px 0; box-shadow:0 10px 30px rgba(18,32,51,.06); }}
table {{ width:100%; border-collapse:collapse; margin:16px 0; font-size:14px; }}
th {{ background:#f1f5f9; text-align:left; color:#334155; }}
th, td {{ border:1px solid var(--line); padding:10px; vertical-align:top; }}
blockquote {{ margin:16px 0; padding:14px 18px; border-left:4px solid var(--gold); background:#fff9ed; }}
.check {{ color:#0b7a45; font-weight:800; }}
.warn {{ color:#9a3412; font-weight:800; }}
@media print {{ .page {{ padding:0; max-width:none; }} .cover, .card {{ box-shadow:none; }} a {{ color:inherit; }} }}
</style>
</head>
<body><main class="page">
<section class="cover"><div class="eyebrow">MagicIA Studio · paquete docente premium</div><h1>{_esc(title)}</h1><p class="subtitle">{_esc(subtitle)}</p><span class="badge">Listo para revisión docente</span><span class="badge">Sin LMS por defecto</span><span class="badge">Auditable</span></section>
{body}
</main></body></html>"""


def _lesson_pack_html(pack: dict[str, Any]) -> str:
    guide = pack.get("teacher_guide", {})
    handout = pack.get("student_handout", {})
    script = guide.get("class_script", [])
    slides = pack.get("slide_outline", [])
    quiz = pack.get("quiz", [])
    script_rows = [[i.get("minute", ""), i.get("phase", ""), i.get("teacher_action", ""), i.get("student_action", "")] for i in script]
    slide_rows = [[s.get("slide", ""), s.get("title", ""), s.get("purpose", "")] for s in slides]
    quiz_rows = [[q.get("type", ""), q.get("question", ""), q.get("answer_key", "")] for q in quiz]
    return f"""
<h2>{_esc(guide.get('title', 'Guía docente'))}</h2>
<div class="card"><h3>Resultado de aprendizaje</h3><p>{_esc(guide.get('learning_outcome', ''))}</p><h3>Propósito docente</h3><p>{_esc(guide.get('purpose', ''))}</p></div>
<h3>Antes de clase</h3>{_ul(guide.get('before_class', []))}
<h3>Guion de clase</h3>{_table(['Minuto','Fase','Acción docente','Acción estudiante'], script_rows)}
<h3>Preguntas del docente</h3>{_ul(guide.get('teacher_questions', []))}
<h3>Errores comunes a vigilar</h3>{_ul(guide.get('common_mistakes', []))}
<h3>Guía del estudiante</h3><div class="card"><p><b>Por qué importa:</b> {_esc(handout.get('why_it_matters', ''))}</p><h4>Ideas clave</h4>{_ul(handout.get('key_ideas', []))}<h4>Práctica</h4>{_ul(handout.get('practice', []))}</div>
<h3>Esquema de diapositivas</h3>{_table(['#','Título','Propósito'], slide_rows)}
<h3>Mini evaluación</h3>{_table(['Tipo','Pregunta','Clave de respuesta'], quiz_rows)}
<blockquote>{_esc(pack.get('copy_ready_announcement', ''))}</blockquote>
"""


def _build_html_documents(course: dict[str, Any], artifacts: list[dict[str, Any]], quality: dict[str, Any]) -> dict[str, str]:
    planning = _artifact_payload(artifacts, "planning_agent")
    plan_rows = planning.get("plan", [])
    assessment = _artifact_payload(artifacts, "assessment_agent")
    assignments = assessment.get("assignments", [])
    document_studio = _artifact_payload(artifacts, "document_studio_agent")
    packs = document_studio.get("lesson_packs", [])
    roi = _artifact_payload(artifacts, "roi_agent")

    plan_html = _table(
        ["Semana", "Tema", "Resultado de aprendizaje", "Pregunta esencial"],
        [[r.get("week"), r.get("topic"), r.get("learning_outcome"), r.get("essential_question")] for r in plan_rows],
    )
    assignments_html_parts = []
    for assignment in assignments:
        rubric_rows = [[r.get("criterion", ""), r.get("points", ""), r.get("evidence_expected", "")] for r in assignment.get("rubric", [])]
        assignments_html_parts.append(
            f"""<div class="card"><h3>{_esc(assignment.get('title', 'Tarea'))}</h3>
<p>{_esc(assignment.get('description', ''))}</p>
<p><b>Semana de entrega:</b> {_esc(assignment.get('due_week', ''))} · <b>Puntos:</b> {_esc(assignment.get('points_possible', ''))} · <b>Tiempo estimado:</b> {_esc(assignment.get('estimated_student_time_minutes', ''))} min</p>
<h4>Instrucciones al estudiante</h4>{_ul(assignment.get('student_instructions', []))}
<h4>Rúbrica</h4>{_table(['Criterio','Puntos','Evidencia esperada'], rubric_rows)}
<blockquote><b>Feedback base:</b> {_esc(assignment.get('feedback_template', ''))}</blockquote></div>"""
        )

    teacher_body = f"""
<h2>Resumen ejecutivo del curso</h2>
<div class="card"><p><b>Institución:</b> {_esc(course.get('institution'))}</p><p><b>Docente:</b> {_esc(course.get('teacher_name'))}</p><p><b>Duración:</b> {_esc(course.get('weeks'))} semanas</p><p><b>Calidad MagicIA:</b> {_esc(quality.get('score'))}/100 · {_esc(_human_readiness(quality.get('readiness')))}</p><p><b>Ahorro estimado:</b> {_esc(roi.get('estimated_hours_removed_per_course_setup', {}).get('total_hours_removed', ''))} horas docentes</p></div>
<h2>Plan semanal</h2>{plan_html}
<h2>Paquetes didácticos por semana</h2>
{''.join(_lesson_pack_html(pack) for pack in packs)}
"""
    assignments_body = f"<h2>Tareas, instrucciones y rúbricas</h2>{''.join(assignments_html_parts) or '<p>No hay tareas generadas.</p>'}"
    quality_rows = [[g.get("name"), "OK" if g.get("passed") else "Pendiente", g.get("severity"), g.get("detail")] for g in quality.get("gates", [])]
    quality_body = f"""
<h2>Reporte de calidad</h2>
<div class="card"><p><b>Readiness:</b> {_esc(_human_readiness(quality.get('readiness')))}</p><p><b>Score:</b> {_esc(quality.get('score'))}/100</p><p><b>Pendientes críticos:</b> {_esc(quality.get('critical_pending_count'))}</p></div>
{_table(['Gate','Estado','Severidad','Detalle'], quality_rows)}
"""
    return {
        "TEACHER_PACK.html": _html_page(f"Paquete docente · {course['title']}", "Planificación, guías, actividades, mini evaluaciones y guion de clase listos para adaptar.", teacher_body),
        "ASSIGNMENTS_AND_RUBRICS.html": _html_page(f"Tareas y rúbricas · {course['title']}", "Instrucciones claras para estudiantes, criterios de evaluación y feedback base.", assignments_body),
        "QUALITY_REPORT.html": _html_page(f"Reporte de calidad · {course['title']}", "Control de excelencia antes de compartir el curso con profesores o estudiantes.", quality_body),
    }



def _add_docx_kv(doc: Any, key: str, value: Any) -> None:
    p = doc.add_paragraph()
    run = p.add_run(f"{key}: ")
    run.bold = True
    p.add_run(str(value if value is not None else ""))


def _add_docx_bullets(doc: Any, items: list[Any]) -> None:
    if not items:
        doc.add_paragraph("Sin elementos registrados.")
        return
    for item in items:
        doc.add_paragraph(str(item), style="List Bullet")


def _add_docx_table(doc: Any, headers: list[str], rows: list[list[Any]]) -> None:
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    hdr = table.rows[0].cells
    for idx, header in enumerate(headers):
        hdr[idx].text = str(header)
        for paragraph in hdr[idx].paragraphs:
            for run in paragraph.runs:
                run.bold = True
    for row in rows:
        cells = table.add_row().cells
        for idx, cell in enumerate(row):
            cells[idx].text = str(cell if cell is not None else "")


def _style_docx(doc: Any) -> None:
    from docx.shared import Pt

    styles = doc.styles
    styles["Normal"].font.name = "Aptos"
    styles["Normal"].font.size = Pt(10.5)
    for name in ["Title", "Heading 1", "Heading 2", "Heading 3"]:
        styles[name].font.name = "Aptos Display"
    for section in doc.sections:
        section.top_margin = Pt(54)
        section.bottom_margin = Pt(54)
        section.left_margin = Pt(54)
        section.right_margin = Pt(54)


def _docx_cover(doc: Any, title: str, subtitle: str, course: dict[str, Any]) -> None:
    from docx.enum.text import WD_ALIGN_PARAGRAPH

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("EDUPILOT OS · ENTREGA DOCENTE PREMIUM")
    r.bold = True
    doc.add_heading(title, 0)
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = doc.add_paragraph(subtitle)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _add_docx_kv(doc, "Curso", course.get("title", ""))
    _add_docx_kv(doc, "Docente", course.get("teacher_name", ""))
    _add_docx_kv(doc, "Institución", course.get("institution", ""))
    _add_docx_kv(doc, "Duración", f"{course.get('weeks', '')} semanas")
    doc.add_page_break()


def _build_docx_documents(course: dict[str, Any], artifacts: list[dict[str, Any]], quality: dict[str, Any], folder: Path) -> list[str]:
    """Create editable Word documents for professors.

    These files are intentionally conservative: clean headings, readable tables, and no heavy
    branding that would block editing inside Word/LibreOffice.
    """
    from docx import Document

    planning = _artifact_payload(artifacts, "planning_agent")
    plan_rows = planning.get("plan", [])
    assessment = _artifact_payload(artifacts, "assessment_agent")
    assignments = assessment.get("assignments", [])
    document_studio = _artifact_payload(artifacts, "document_studio_agent")
    packs = document_studio.get("lesson_packs", [])
    roi = _artifact_payload(artifacts, "roi_agent")

    created: list[str] = []

    teacher_doc = Document()
    _style_docx(teacher_doc)
    _docx_cover(teacher_doc, "Paquete docente del curso", "Plan maestro, guías, actividades y criterios de excelencia listos para adaptar.", course)
    teacher_doc.add_heading("Resumen ejecutivo", 1)
    _add_docx_kv(teacher_doc, "Calidad MagicIA", f"{quality.get('score', 0)}/100 · {_human_readiness(quality.get('readiness', ''))}")
    _add_docx_kv(teacher_doc, "Ahorro estimado", f"{roi.get('estimated_hours_removed_per_course_setup', {}).get('total_hours_removed', 0)} horas docentes")
    teacher_doc.add_heading("Plan maestro semanal", 1)
    _add_docx_table(teacher_doc, ["Semana", "Tema", "Resultado de aprendizaje", "Pregunta esencial"], [[r.get("week"), r.get("topic"), r.get("learning_outcome"), r.get("essential_question")] for r in plan_rows])
    teacher_doc.add_heading("Guías docentes por semana", 1)
    for pack in packs:
        guide = pack.get("teacher_guide", {})
        teacher_doc.add_heading(f"Semana {pack.get('week')}: {pack.get('topic')}", 2)
        teacher_doc.add_paragraph(guide.get("purpose", ""))
        teacher_doc.add_heading("Antes de clase", 3)
        _add_docx_bullets(teacher_doc, guide.get("before_class", []))
        teacher_doc.add_heading("Guion de clase", 3)
        _add_docx_table(teacher_doc, ["Min", "Fase", "Acción docente", "Acción estudiante"], [[i.get("minute", ""), i.get("phase", ""), i.get("teacher_action", ""), i.get("student_action", "")] for i in guide.get("class_script", [])])
        teacher_doc.add_heading("Preguntas poderosas", 3)
        _add_docx_bullets(teacher_doc, guide.get("teacher_questions", []))
        teacher_doc.add_heading("Errores comunes a vigilar", 3)
        _add_docx_bullets(teacher_doc, guide.get("common_mistakes", []))
    path = folder / "01_PAQUETE_DOCENTE_PREMIUM.docx"
    teacher_doc.save(path)
    created.append(path.name)

    assign_doc = Document()
    _style_docx(assign_doc)
    _docx_cover(assign_doc, "Tareas y rúbricas", "Instrucciones para estudiantes, criterios medibles y feedback base.", course)
    for assignment in assignments:
        assign_doc.add_heading(assignment.get("title", "Tarea"), 1)
        assign_doc.add_paragraph(assignment.get("description", ""))
        _add_docx_kv(assign_doc, "Semana de entrega", assignment.get("due_week", ""))
        _add_docx_kv(assign_doc, "Puntos", assignment.get("points_possible", ""))
        _add_docx_kv(assign_doc, "Tiempo estimado", f"{assignment.get('estimated_student_time_minutes', '')} minutos")
        assign_doc.add_heading("Instrucciones al estudiante", 2)
        _add_docx_bullets(assign_doc, assignment.get("student_instructions", []))
        assign_doc.add_heading("Rúbrica", 2)
        _add_docx_table(assign_doc, ["Criterio", "Puntos", "Evidencia esperada"], [[r.get("criterion"), r.get("points"), r.get("evidence_expected")] for r in assignment.get("rubric", [])])
        assign_doc.add_heading("Feedback base", 2)
        assign_doc.add_paragraph(assignment.get("feedback_template", ""))
    path = folder / "02_TAREAS_Y_RUBRICAS.docx"
    assign_doc.save(path)
    created.append(path.name)

    student_doc = Document()
    _style_docx(student_doc)
    _docx_cover(student_doc, "Guía del estudiante", "Resumen claro de cada semana, práctica y mini evaluación.", course)
    for pack in packs:
        handout = pack.get("student_handout", {})
        student_doc.add_heading(f"Semana {pack.get('week')}: {pack.get('topic')}", 1)
        student_doc.add_paragraph(handout.get("why_it_matters", ""))
        student_doc.add_heading("Ideas clave", 2)
        _add_docx_bullets(student_doc, handout.get("key_ideas", []))
        student_doc.add_heading("Práctica", 2)
        _add_docx_bullets(student_doc, handout.get("practice", []))
        student_doc.add_heading("Mini evaluación", 2)
        _add_docx_table(student_doc, ["Tipo", "Pregunta", "Clave esperada"], [[q.get("type"), q.get("question"), q.get("answer_key")] for q in pack.get("quiz", [])])
    path = folder / "03_GUIA_DEL_ESTUDIANTE.docx"
    student_doc.save(path)
    created.append(path.name)

    return created

def export_course_bundle(course_id: str) -> dict[str, Any]:
    course = repo.get_course(course_id)
    if not course:
        return {"ok": False, "error": "course_not_found", "course_id": course_id}

    artifacts = repo.list_artifacts(course_id)
    approvals = [a for a in repo.list_approvals() if a["course_id"] == course_id]
    sources = repo.list_course_sources(course_id)
    quality = evaluate_course_quality(course_id)

    folder = EXPORT_ROOT / f"{_safe_name(course['title'])}_{course_id}"
    folder.mkdir(parents=True, exist_ok=True)

    bundle = {
        "exported_at": utcnow(),
        "course": course,
        "artifacts": artifacts,
        "approvals": approvals,
        "sources": sources,
        "quality": quality,
        "note": "Respaldo técnico. La experiencia docente usa documentos DOCX/HTML/Markdown, no JSON crudo.",
    }
    _write_text(folder / "course_bundle.json", json.dumps(bundle, ensure_ascii=False, indent=2))

    source_lines = ["# Índice de fuentes cargadas", "", "Este archivo resume los materiales que el docente subió como base del paquete.", ""]
    if sources:
        for src in sources:
            source_lines.append(f"- **{src['filename']}** · estado: {src['extraction_status']} · caracteres extraídos: {len(src.get('extracted_text') or '')}")
    else:
        source_lines.append("- No se cargaron archivos externos; el paquete se generó desde el sílabo pegado en la web.")
    _write_text(folder / "SOURCE_INDEX.md", "\n".join(source_lines))

    planning = _artifact_payload(artifacts, "planning_agent")
    plan_rows = planning.get("plan", [])
    with (folder / "weekly_plan.csv").open("w", newline="", encoding="utf-8") as fh:
        fieldnames = ["week", "topic", "learning_outcome", "essential_question"]
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for row in plan_rows:
            writer.writerow({k: row.get(k, "") for k in fieldnames})

    assessment = _artifact_payload(artifacts, "assessment_agent")
    assignment_rows = assessment.get("assignments", [])
    with (folder / "assignments.csv").open("w", newline="", encoding="utf-8") as fh:
        fieldnames = ["title", "due_week", "points_possible", "estimated_student_time_minutes", "description"]
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for row in assignment_rows:
            writer.writerow({k: row.get(k, "") for k in fieldnames})

    with (folder / "gradebook_template.csv").open("w", newline="", encoding="utf-8") as fh:
        fieldnames = ["student_id", "assignment_id", "score", "evidence", "teacher_approved"]
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerow({"student_id": "demo_student_001", "assignment_id": "demo_assignment_001", "score": 0, "evidence": "", "teacher_approved": "false"})

    document_studio = _artifact_payload(artifacts, "document_studio_agent")
    packs = document_studio.get("lesson_packs", [])
    lessons_dir = folder / "lesson_packs"
    lessons_dir.mkdir(exist_ok=True)
    for pack in packs:
        filename_base = f"week_{int(pack.get('week', 0)):02d}_{_safe_name(pack.get('topic', 'tema'))}"
        _write_text(lessons_dir / f"{filename_base}.md", render_lesson_pack_markdown(pack))
        _write_text(lessons_dir / f"{filename_base}.html", _html_page(pack.get("teacher_guide", {}).get("title", "Guía semanal"), "Guía semanal lista para imprimir o compartir.", _lesson_pack_html(pack)))

    combined = [f"# Paquete docente · {course['title']}", "", f"Docente: {course['teacher_name']}", f"Institución: {course.get('institution','')}", "", "## Índice de semanas"]
    combined.append(markdown_table(["Semana", "Tema", "Resultado"], [[r.get("week"), r.get("topic"), r.get("learning_outcome")] for r in plan_rows]))
    combined.append("\n## Paquetes didácticos\n")
    for pack in packs:
        combined.append(render_lesson_pack_markdown(pack))
        combined.append("\n---\n")
    _write_text(folder / "TEACHER_PACK.md", "\n".join(combined))

    rubrics = [f"# Tareas y rúbricas · {course['title']}\n"]
    for assignment in assignment_rows:
        rubrics.append(f"## {assignment['title']}\n")
        rubrics.append(assignment.get("description", ""))
        rubrics.append("\n### Instrucciones al estudiante")
        rubrics.extend([f"- {item}" for item in assignment.get("student_instructions", [])])
        rubric_rows = [[r["criterion"], r["points"], r["evidence_expected"]] for r in assignment.get("rubric", [])]
        rubrics.append("\n### Rúbrica")
        rubrics.append(markdown_table(["Criterio", "Puntos", "Evidencia esperada"], rubric_rows))
        rubrics.append(f"\n**Plantilla de feedback:** {assignment.get('feedback_template', '')}\n")
    _write_text(folder / "ASSIGNMENTS_AND_RUBRICS.md", "\n".join(rubrics))

    quality_lines = [
        f"# Reporte de calidad · {course['title']}",
        "",
        f"Estado: **{_human_readiness(quality.get('readiness'))}**",
        f"Score: **{quality.get('score')} / 100**",
        "",
        "## Gates",
        markdown_table(["Gate", "Estado", "Severidad", "Detalle"], [[g['name'], 'OK' if g['passed'] else 'PENDIENTE', g['severity'], g['detail']] for g in quality.get('gates', [])]),
    ]
    _write_text(folder / "QUALITY_REPORT.md", "\n".join(quality_lines))

    for name, content in _build_html_documents(course, artifacts, quality).items():
        _write_text(folder / name, content)

    try:
        docx_files = _build_docx_documents(course, artifacts, quality, folder)
    except Exception as exc:  # pragma: no cover - depends on local document libraries
        docx_files = []
        _write_text(folder / "DOCX_EXPORT_WARNING.txt", f"No se pudieron crear documentos DOCX: {exc}")

    index = f"""# MagicIA Studio v1.0 · Export docente premium

Curso: **{course['title']}**  
Docente: **{course['teacher_name']}**  
Exportado: **{utcnow()}**

## Archivos premium para profesor

- `01_PAQUETE_DOCENTE_PREMIUM.docx`: documento Word principal para editar o entregar.
- `02_TAREAS_Y_RUBRICAS.docx`: tareas, instrucciones y rúbricas en Word.
- `03_GUIA_DEL_ESTUDIANTE.docx`: guía editable para estudiantes.
- `TEACHER_PACK.html`: versión limpia para leer, imprimir o compartir.
- `TEACHER_PACK.md`: versión editable en Markdown.
- `ASSIGNMENTS_AND_RUBRICS.html`: tareas y rúbricas en formato presentable.
- `ASSIGNMENTS_AND_RUBRICS.md`: versión editable.
- `QUALITY_REPORT.html`: reporte visual de calidad.
- `weekly_plan.csv`: planificación para Excel/Sheets.
- `assignments.csv`: tareas estructuradas.
- `gradebook_template.csv`: plantilla de notas local con aprobación docente.
- `lesson_packs/`: guía semanal individual en HTML y Markdown.
- `SOURCE_INDEX.md`: resumen de sílabos, libros y lecturas cargadas.
- `course_bundle.json`: respaldo técnico para auditoría o integración.

## Principio operativo

MagicIA prepara, organiza, calcula y exporta. El docente aprueba. Moodle/Canvas/Classroom/Teams quedan apagados hasta credenciales, sandbox y permisos institucionales.
"""
    _write_text(folder / "README_EXPORT.md", index)

    zip_path = folder.with_suffix(".zip")
    if zip_path.exists():
        zip_path.unlink()
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path in folder.rglob("*"):
            if path.is_file():
                zf.write(path, arcname=path.relative_to(folder.parent))

    files = sorted(str(p.relative_to(folder)) for p in folder.rglob("*") if p.is_file())
    return {"ok": True, "course_id": course_id, "folder": str(folder), "zip_file": str(zip_path), "files": files}


def teacher_preview(course_id: str) -> dict[str, Any]:
    course = repo.get_course(course_id)
    if not course:
        return {"ok": False, "error": "course_not_found", "course_id": course_id}
    artifacts = repo.list_artifacts(course_id)
    sources = repo.list_course_sources(course_id)
    quality = evaluate_course_quality(course_id)
    planning = _artifact_payload(artifacts, "planning_agent")
    materials = _artifact_payload(artifacts, "materials_agent")
    assessment = _artifact_payload(artifacts, "assessment_agent")
    document_studio = _artifact_payload(artifacts, "document_studio_agent")
    roi = _artifact_payload(artifacts, "roi_agent")
    comms = _artifact_payload(artifacts, "comms_agent")
    return {
        "ok": True,
        "course": course,
        "quality": quality,
        "summary": {
            "weeks": len(planning.get("plan", [])),
            "assignments": len(assessment.get("assignments", [])),
            "lesson_packs": len(document_studio.get("lesson_packs", [])),
            "materials": len(materials.get("materials", [])),
            "estimated_hours_saved": roi.get("estimated_hours_removed_per_course_setup", {}).get("total_hours_removed", 0),
            "readiness": quality.get("readiness"),
            "score": quality.get("score"),
        },
        "planning": planning.get("plan", []),
        "assignments": assessment.get("assignments", []),
        "lesson_packs": document_studio.get("lesson_packs", []),
        "announcements": comms.get("announcements", []),
        "sources": [
            {
                "filename": src.get("filename"),
                "status": src.get("extraction_status"),
                "chars": len(src.get("extracted_text") or ""),
            }
            for src in sources
        ],
    }
