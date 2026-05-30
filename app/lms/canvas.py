from __future__ import annotations

from typing import Any

import httpx

from app.core.config import settings
from app.lms.base import LMSResult


class CanvasConnector:
    name = "canvas"

    def _headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {settings.canvas_access_token}"}

    def _ready(self) -> bool:
        return bool(settings.canvas_base_url and settings.canvas_access_token)

    def publish_assignment(self, course_id: str, assignment: dict[str, Any], dry_run: bool = True) -> LMSResult:
        payload = {
            "assignment": {
                "name": assignment["title"],
                "description": assignment["description"],
                "points_possible": assignment.get("points_possible", 100),
                "published": False,
            }
        }
        if dry_run or not self._ready():
            return LMSResult(True, self.name, "publish_assignment", True, {"course_id": course_id, **payload}, {"status": "dry_run_or_missing_credentials"})
        url = f"{settings.canvas_base_url.rstrip('/')}/api/v1/courses/{course_id}/assignments"
        response = httpx.post(url, headers=self._headers(), json=payload, timeout=30)
        return LMSResult(response.is_success, self.name, "publish_assignment", False, payload, response.json())

    def update_grade(self, course_id: str, assignment_id: str, student_id: str, score: float, dry_run: bool = True) -> LMSResult:
        payload = {"submission": {"posted_grade": str(score)}}
        if dry_run or not self._ready():
            return LMSResult(True, self.name, "update_grade", True, {"course_id": course_id, "assignment_id": assignment_id, "student_id": student_id, **payload}, {"status": "dry_run_or_missing_credentials"})
        url = f"{settings.canvas_base_url.rstrip('/')}/api/v1/courses/{course_id}/assignments/{assignment_id}/submissions/{student_id}"
        response = httpx.put(url, headers=self._headers(), data=payload, timeout=30)
        return LMSResult(response.is_success, self.name, "update_grade", False, payload, response.json())

    def send_announcement(self, course_id: str, message: dict[str, Any], dry_run: bool = True) -> LMSResult:
        payload = {"title": message.get("title", "Aviso del curso"), "message": message.get("body", "")}
        if dry_run or not self._ready():
            return LMSResult(True, self.name, "send_announcement", True, {"course_id": course_id, **payload}, {"status": "dry_run_or_missing_credentials"})
        url = f"{settings.canvas_base_url.rstrip('/')}/api/v1/announcements"
        response = httpx.post(url, headers=self._headers(), data={**payload, "context_codes[]": f"course_{course_id}"}, timeout=30)
        return LMSResult(response.is_success, self.name, "send_announcement", False, payload, response.json())
