from __future__ import annotations

from app.lms.canvas import CanvasConnector
from app.lms.classroom import GoogleClassroomConnector
from app.lms.microsoft_graph import MicrosoftGraphEducationConnector
from app.lms.mock import MockLMSConnector
from app.lms.moodle import MoodleConnector


def get_connector(name: str):
    normalized = (name or "mock").strip().lower()
    if normalized == "canvas":
        return CanvasConnector()
    if normalized == "moodle":
        return MoodleConnector()
    if normalized in {"classroom", "google_classroom", "google"}:
        return GoogleClassroomConnector()
    if normalized in {"microsoft_graph", "teams", "ms_graph"}:
        return MicrosoftGraphEducationConnector()
    return MockLMSConnector()
