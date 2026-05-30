from __future__ import annotations

from typing import Any

from app.agents.base import AgentResult, BaseAgent
from app.services.syllabus import build_week_structure, parse_syllabus, topic_for_week


class PlanningAgent(BaseAgent):
    name = "planning_agent"

    def run(self, course: dict[str, Any], context: dict[str, Any] | None = None) -> AgentResult:
        weeks = int(course["weeks"])
        profile = parse_syllabus(course["syllabus"], weeks)

        plan = []
        for week in range(1, weeks + 1):
            topic = topic_for_week(profile.normalized_topics, week)
            plan.append(build_week_structure(topic, week, course.get("level", "universidad")))

        payload = {
            "course_title": course["title"],
            "weeks": weeks,
            "syllabus_profile": {
                "topics": profile.normalized_topics,
                "competencies": profile.competencies,
                "warnings": profile.warnings,
            },
            "plan": plan,
            "approval_policy": "El docente revisa y aprueba antes de usar o publicar.",
            "no_lms_mode": True,
        }
        return AgentResult(self.name, "Plan académico semanal de alta claridad", payload, requires_approval=True)
