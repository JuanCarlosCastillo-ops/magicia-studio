from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol


@dataclass
class LMSResult:
    ok: bool
    connector: str
    action: str
    dry_run: bool
    payload: dict[str, Any]
    response: dict[str, Any]


class LMSConnector(Protocol):
    name: str

    def publish_assignment(self, course_id: str, assignment: dict[str, Any], dry_run: bool = True) -> LMSResult:
        ...

    def update_grade(
        self,
        course_id: str,
        assignment_id: str,
        student_id: str,
        score: float,
        dry_run: bool = True,
    ) -> LMSResult:
        ...

    def send_announcement(self, course_id: str, message: dict[str, Any], dry_run: bool = True) -> LMSResult:
        ...
