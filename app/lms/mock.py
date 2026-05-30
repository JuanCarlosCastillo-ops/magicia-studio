from __future__ import annotations

from typing import Any

from app.lms.base import LMSResult


class MockLMSConnector:
    name = "mock"

    def publish_assignment(self, course_id: str, assignment: dict[str, Any], dry_run: bool = True) -> LMSResult:
        return LMSResult(
            ok=True,
            connector=self.name,
            action="publish_assignment",
            dry_run=dry_run,
            payload={"course_id": course_id, "assignment": assignment},
            response={"external_id": f"mock_assignment_{assignment.get('due_week', 'x')}", "status": "simulated"},
        )

    def update_grade(
        self,
        course_id: str,
        assignment_id: str,
        student_id: str,
        score: float,
        dry_run: bool = True,
    ) -> LMSResult:
        return LMSResult(
            ok=True,
            connector=self.name,
            action="update_grade",
            dry_run=dry_run,
            payload={"course_id": course_id, "assignment_id": assignment_id, "student_id": student_id, "score": score},
            response={"status": "simulated"},
        )

    def send_announcement(self, course_id: str, message: dict[str, Any], dry_run: bool = True) -> LMSResult:
        return LMSResult(
            ok=True,
            connector=self.name,
            action="send_announcement",
            dry_run=dry_run,
            payload={"course_id": course_id, "message": message},
            response={"status": "simulated"},
        )
