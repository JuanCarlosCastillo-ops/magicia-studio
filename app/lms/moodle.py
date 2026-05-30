from __future__ import annotations

from typing import Any

import httpx

from app.core.config import settings
from app.lms.base import LMSResult


class MoodleConnector:
    name = "moodle"

    def _endpoint(self) -> str:
        return f"{settings.moodle_base_url.rstrip('/')}/webservice/rest/server.php"

    def _ready(self) -> bool:
        return bool(settings.moodle_base_url and settings.moodle_token)

    def _call(self, function: str, payload: dict[str, Any]) -> dict[str, Any]:
        params = {
            "wstoken": settings.moodle_token,
            "wsfunction": function,
            "moodlewsrestformat": settings.moodle_rest_format,
        }
        response = httpx.post(self._endpoint(), params=params, data=payload, timeout=30)
        response.raise_for_status()
        return response.json()

    def publish_assignment(self, course_id: str, assignment: dict[str, Any], dry_run: bool = True) -> LMSResult:
        payload = {
            "courseid": course_id,
            "name": assignment["title"],
            "intro": assignment["description"],
            "grade": assignment.get("points_possible", 100),
        }
        if dry_run or not self._ready():
            return LMSResult(True, self.name, "publish_assignment", True, payload, {"status": "dry_run_or_missing_credentials", "function": settings.moodle_assignment_create_function})
        response = self._call(settings.moodle_assignment_create_function, payload)
        return LMSResult(True, self.name, "publish_assignment", False, payload, response)

    def update_grade(self, course_id: str, assignment_id: str, student_id: str, score: float, dry_run: bool = True) -> LMSResult:
        payload = {
            "assignmentid": assignment_id,
            "userid": student_id,
            "grade": score,
            "attemptnumber": -1,
            "addattempt": 0,
            "workflowstate": "graded",
            "plugindata": {},
        }
        if dry_run or not self._ready():
            return LMSResult(True, self.name, "update_grade", True, payload, {"status": "dry_run_or_missing_credentials", "function": settings.moodle_grade_update_function})
        response = self._call(settings.moodle_grade_update_function, payload)
        return LMSResult(True, self.name, "update_grade", False, payload, response)

    def send_announcement(self, course_id: str, message: dict[str, Any], dry_run: bool = True) -> LMSResult:
        payload = {"courseid": course_id, "subject": message.get("title", "Aviso"), "message": message.get("body", "")}
        return LMSResult(True, self.name, "send_announcement", True, payload, {"status": "export_only", "note": "Moodle announcements vary by site/plugin; enable a local web service function for real publishing."})
