from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field

Role = Literal["admin", "coordinator", "teacher", "reviewer", "viewer"]


class LoginRequest(BaseModel):
    email: str
    password: str = Field(min_length=8)


class UserCreate(BaseModel):
    email: str
    name: str = Field(min_length=2)
    role: Role = "teacher"
    password: str = Field(min_length=8)


class UserResponse(BaseModel):
    id: str
    email: str
    name: str
    role: Role
    is_active: int
    created_at: str


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class CourseCreate(BaseModel):
    title: str = Field(min_length=3, examples=["Sistemas Eléctricos de Potencia I"])
    level: str = Field(default="universidad")
    teacher_name: str | None = Field(default=None)
    weeks: int = Field(default=16, ge=1, le=32)
    syllabus: str = Field(min_length=10)
    institution: str = Field(default="Piloto MagicIA")
    visibility: Literal["private", "institutional"] = "private"


class CourseResponse(BaseModel):
    id: str
    title: str
    level: str
    teacher_name: str
    weeks: int
    institution: str = "Piloto MagicIA"
    visibility: str = "private"
    status: str = "draft"
    owner_user_id: str = ""
    created_at: str


class WorkflowRequest(BaseModel):
    course_id: str
    connector: str = Field(default="no_lms", description="no_lms, mock, canvas, moodle, classroom, microsoft_graph")
    target_lms_course_id: str | None = Field(default=None)
    create_publish_approvals: bool = False


class ArtifactResponse(BaseModel):
    id: str
    course_id: str
    kind: str
    title: str
    payload: dict[str, Any]
    status: str
    created_at: str


class ApprovalDecision(BaseModel):
    decision: Literal["approved", "rejected"]
    note: str | None = None


class ApprovalResponse(BaseModel):
    id: str
    artifact_id: str
    course_id: str
    action: str
    connector: str
    status: str
    risk: str = "medium"
    requires_second_review: int = 0
    payload: dict[str, Any]
    result: dict[str, Any] | None = None
    created_at: str
    decided_at: str | None = None
    decided_by: str | None = None
    reviewer_note: str | None = None


class LMSPublishRequest(BaseModel):
    dry_run: bool | None = None


class GradeItem(BaseModel):
    name: str
    weight: float = Field(ge=0)
    score: float = Field(ge=0, le=100)


class GradeCalculationRequest(BaseModel):
    student_id: str
    items: list[GradeItem]


class GradeCalculationResponse(BaseModel):
    student_id: str
    final_score: float
    status: str
    details: dict[str, Any]


class GradeUpdateQueueRequest(BaseModel):
    course_id: str
    connector: str = "mock"
    lms_course_id: str | None = None
    assignment_id: str
    student_id: str
    score: float = Field(ge=0, le=100)
    evidence: str = Field(min_length=12, description="Resumen del cálculo, rúbrica o evidencia revisada por el docente.")


class ExportResponse(BaseModel):
    ok: bool
    course_id: str
    folder: str | None = None
    zip_file: str | None = None
    files: list[str] = []
    error: str | None = None


class LMSConnectionCreate(BaseModel):
    connector: Literal["no_lms", "mock", "canvas", "moodle", "classroom", "microsoft_graph"] = "no_lms"
    label: str = Field(min_length=3)
    base_url: str = ""
    secrets_present: bool = False
    status: Literal["disabled", "sandbox", "ready"] = "disabled"
