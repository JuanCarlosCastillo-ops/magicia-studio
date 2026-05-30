from __future__ import annotations

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile

from app.core.security import get_current_user, has_course_access, require_roles
from app.schemas import CourseCreate, CourseResponse
from app.services.audit import log_event
from app.services.material_ingestion import SUPPORTED_EXTENSIONS, extract_material
from app.services import repository as repo

router = APIRouter(prefix="/api/courses", tags=["courses"])

COURSE_FIELDS = ["id", "title", "level", "teacher_name", "weeks", "institution", "visibility", "status", "owner_user_id", "created_at"]


@router.post("", response_model=CourseResponse)
def create_course(payload: CourseCreate, user: dict = Depends(require_roles("admin", "coordinator", "teacher"))) -> dict:
    course = repo.create_course(
        title=payload.title,
        level=payload.level,
        teacher_name=payload.teacher_name or user["name"],
        weeks=payload.weeks,
        syllabus=payload.syllabus,
        owner_user_id=user["id"] if user.get("id") != "operator" else "",
        institution=payload.institution,
        visibility=payload.visibility,
        status="draft",
    )
    log_event(user["email"], "course.created", "course", course["id"], {"title": payload.title, "weeks": payload.weeks})
    return {k: course.get(k, "") for k in COURSE_FIELDS}


@router.get("", response_model=list[CourseResponse])
def list_courses(user: dict = Depends(get_current_user)) -> list[dict]:
    return [{k: course.get(k, "") for k in COURSE_FIELDS} for course in repo.list_courses_for_user(user)]


@router.get("/{course_id}")
def get_course(course_id: str, user: dict = Depends(get_current_user)) -> dict:
    course = repo.get_course(course_id)
    if not has_course_access(user, course):
        raise HTTPException(404, "Course not found")
    artifacts = repo.list_artifacts(course_id)
    return {**course, "artifacts": artifacts}


@router.post("/{course_id}/sources")
async def upload_course_sources(
    course_id: str,
    files: list[UploadFile] = File(default=[]),
    user: dict = Depends(require_roles("admin", "coordinator", "teacher")),
) -> dict:
    course = repo.get_course(course_id)
    if not has_course_access(user, course):
        raise HTTPException(404, "Course not found")
    uploaded = []
    for file in files:
        raw = await file.read()
        result = extract_material(file.filename or "material", file.content_type or "application/octet-stream", raw)
        source = repo.create_course_source(
            course_id=course_id,
            filename=result.filename,
            content_type=result.content_type,
            extracted_text=result.text,
            extraction_status=result.status,
        )
        uploaded.append({
            "id": source["id"],
            "filename": result.filename,
            "status": result.status,
            "chars": len(result.text),
            "warning": result.warning,
        })
    log_event(user["email"], "course.sources_uploaded", "course", course_id, {"files": len(uploaded)})
    return {"course_id": course_id, "supported_extensions": sorted(SUPPORTED_EXTENSIONS), "sources": uploaded}


@router.get("/{course_id}/sources")
def list_course_sources(course_id: str, user: dict = Depends(get_current_user)) -> dict:
    course = repo.get_course(course_id)
    if not has_course_access(user, course):
        raise HTTPException(404, "Course not found")
    sources = repo.list_course_sources(course_id)
    return {
        "course_id": course_id,
        "sources": [
            {
                "id": src["id"],
                "filename": src["filename"],
                "content_type": src["content_type"],
                "status": src["extraction_status"],
                "chars": len(src.get("extracted_text") or ""),
                "created_at": src["created_at"],
            }
            for src in sources
        ],
    }
