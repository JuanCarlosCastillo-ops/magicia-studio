from __future__ import annotations

from typing import Any

from app.core.config import settings
from app.lms.base import LMSResult


class GoogleClassroomConnector:
    name = "classroom"

    def _ready(self) -> bool:
        return bool(settings.google_classroom_credentials_file or settings.google_classroom_token_file)

    def _service(self):  # pragma: no cover - depends on Google credentials
        from google.oauth2.credentials import Credentials
        from googleapiclient.discovery import build

        if not settings.google_classroom_token_file:
            raise RuntimeError("Set GOOGLE_CLASSROOM_TOKEN_FILE with OAuth credentials for a teacher account.")
        creds = Credentials.from_authorized_user_file(
            settings.google_classroom_token_file,
            scopes=[
                "https://www.googleapis.com/auth/classroom.coursework.me",
                "https://www.googleapis.com/auth/classroom.coursework.students",
                "https://www.googleapis.com/auth/classroom.rosters.readonly",
            ],
        )
        return build("classroom", "v1", credentials=creds)

    def publish_assignment(self, course_id: str, assignment: dict[str, Any], dry_run: bool = True) -> LMSResult:
        body = {
            "title": assignment["title"],
            "description": assignment["description"],
            "workType": "ASSIGNMENT",
            "state": "DRAFT",
            "maxPoints": assignment.get("points_possible", 100),
        }
        if dry_run or not self._ready():
            return LMSResult(True, self.name, "publish_assignment", True, {"course_id": course_id, "body": body}, {"status": "dry_run_or_missing_credentials"})
        response = self._service().courses().courseWork().create(courseId=course_id, body=body).execute()
        return LMSResult(True, self.name, "publish_assignment", False, body, response)

    def update_grade(self, course_id: str, assignment_id: str, student_id: str, score: float, dry_run: bool = True) -> LMSResult:
        body = {"draftGrade": score, "assignedGrade": score}
        if dry_run or not self._ready():
            return LMSResult(True, self.name, "update_grade", True, {"course_id": course_id, "assignment_id": assignment_id, "student_id": student_id, **body}, {"status": "dry_run_or_missing_credentials"})
        response = (
            self._service()
            .courses()
            .courseWork()
            .studentSubmissions()
            .patch(
                courseId=course_id,
                courseWorkId=assignment_id,
                id=student_id,
                updateMask="draftGrade,assignedGrade",
                body=body,
            )
            .execute()
        )
        return LMSResult(True, self.name, "update_grade", False, body, response)

    def send_announcement(self, course_id: str, message: dict[str, Any], dry_run: bool = True) -> LMSResult:
        body = {"text": message.get("body", ""), "state": "DRAFT"}
        if dry_run or not self._ready():
            return LMSResult(True, self.name, "send_announcement", True, {"course_id": course_id, "body": body}, {"status": "dry_run_or_missing_credentials"})
        response = self._service().courses().announcements().create(courseId=course_id, body=body).execute()
        return LMSResult(True, self.name, "send_announcement", False, body, response)
