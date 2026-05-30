from __future__ import annotations

from typing import Any

import httpx

from app.core.config import settings
from app.lms.base import LMSResult


class MicrosoftGraphEducationConnector:
    name = "microsoft_graph"
    base_url = "https://graph.microsoft.com/v1.0"

    def _ready(self) -> bool:
        return bool(settings.ms_tenant_id and settings.ms_client_id and settings.ms_client_secret)

    def _token(self) -> str:  # pragma: no cover - depends on Microsoft credentials
        import msal

        app = msal.ConfidentialClientApplication(
            settings.ms_client_id,
            authority=f"https://login.microsoftonline.com/{settings.ms_tenant_id}",
            client_credential=settings.ms_client_secret,
        )
        result = app.acquire_token_for_client(scopes=[settings.ms_graph_scope])
        if "access_token" not in result:
            raise RuntimeError(result.get("error_description", "Could not acquire Microsoft Graph token."))
        return result["access_token"]

    def _headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {self._token()}", "Content-Type": "application/json"}

    def publish_assignment(self, course_id: str, assignment: dict[str, Any], dry_run: bool = True) -> LMSResult:
        body = {
            "displayName": assignment["title"],
            "instructions": {"contentType": "text", "content": assignment["description"]},
            "grading": {"@odata.type": "#microsoft.graph.educationAssignmentPointsGradeType", "maxPoints": assignment.get("points_possible", 100)},
            "status": "draft",
        }
        if dry_run or not self._ready():
            return LMSResult(True, self.name, "publish_assignment", True, {"class_id": course_id, "body": body}, {"status": "dry_run_or_missing_credentials"})
        url = f"{self.base_url}/education/classes/{course_id}/assignments"
        response = httpx.post(url, headers=self._headers(), json=body, timeout=30)
        return LMSResult(response.is_success, self.name, "publish_assignment", False, body, response.json())

    def update_grade(self, course_id: str, assignment_id: str, student_id: str, score: float, dry_run: bool = True) -> LMSResult:
        body = {"outcome": {"@odata.type": "#microsoft.graph.educationPointsOutcome", "points": {"points": score}}}
        if dry_run or not self._ready():
            return LMSResult(True, self.name, "update_grade", True, {"class_id": course_id, "assignment_id": assignment_id, "student_id": student_id, "body": body}, {"status": "dry_run_or_missing_credentials"})
        # Microsoft Graph grades are normally updated on a submission outcome endpoint.
        url = f"{self.base_url}/education/classes/{course_id}/assignments/{assignment_id}/submissions/{student_id}/outcomes"
        response = httpx.patch(url, headers=self._headers(), json=body, timeout=30)
        return LMSResult(response.is_success, self.name, "update_grade", False, body, response.json())

    def send_announcement(self, course_id: str, message: dict[str, Any], dry_run: bool = True) -> LMSResult:
        payload = {"class_id": course_id, "message": message}
        return LMSResult(True, self.name, "send_announcement", True, payload, {"status": "export_only", "note": "Use Teams channel/messages or school-approved workflow for announcements."})
