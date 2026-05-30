from __future__ import annotations

from typing import Any

from app.agents.assessment_agent import AssessmentAgent
from app.agents.auditor_agent import AuditorAgent
from app.agents.base import AgentResult, LLMClient
from app.agents.comms_agent import CommsAgent
from app.agents.document_studio_agent import DocumentStudioAgent
from app.agents.grading_agent import GradingAgent
from app.agents.lms_ops_agent import LMSOpsAgent
from app.agents.materials_agent import MaterialsAgent
from app.agents.monitoring_agent import MonitoringAgent
from app.agents.planning_agent import PlanningAgent
from app.agents.roi_agent import ROIAgent
from app.agents.self_review_agent import SelfReviewAgent


class CourseFederationOrchestrator:
    """Runs the teacher-operations federation in a controlled sequence.

    v1.4 default philosophy: deliver value without LMS first. LMS actions are optional,
    approval-gated and dry-run unless explicitly configured by an institution.
    """

    def __init__(self) -> None:
        llm = LLMClient()
        self.planning = PlanningAgent(llm)
        self.materials = MaterialsAgent(llm)
        self.assessment = AssessmentAgent(llm)
        self.document_studio = DocumentStudioAgent(llm)
        self.grading = GradingAgent(llm)
        self.monitoring = MonitoringAgent(llm)
        self.comms = CommsAgent(llm)
        self.lms_ops = LMSOpsAgent(llm)
        self.roi = ROIAgent(llm)
        self.self_review = SelfReviewAgent(llm)
        self.auditor = AuditorAgent(llm)

    def run(self, course: dict[str, Any]) -> list[AgentResult]:
        results: list[AgentResult] = []
        planning = self.planning.run(course)
        results.append(planning)

        context = {"plan": planning.payload["plan"]}
        materials = self.materials.run(course, context)
        assessment = self.assessment.run(course, context)
        context["assignments"] = assessment.payload.get("assignments", [])
        document_studio = self.document_studio.run(course, context)
        context["document_studio"] = document_studio.payload
        grading = self.grading.run(course, context)
        monitoring = self.monitoring.run(course, context)
        comms = self.comms.run(course, context)
        lms_ops = self.lms_ops.run(course, context)
        roi = self.roi.run(course, context)
        self_review = self.self_review.run(course, context)

        results.extend([materials, assessment, document_studio, grading, monitoring, comms, lms_ops, roi, self_review])

        actions = []
        for assignment in assessment.payload.get("assignments", []):
            actions.append({"action": "publish_assignment", "payload": assignment, "risk": "medium", "default": "disabled_until_lms"})
        actions.append({"action": "publish_messages", "payload": comms.payload, "risk": "medium", "default": "disabled_until_lms"})
        actions.append({"action": "approve_gradebook_policy", "payload": grading.payload, "risk": "high", "default": "teacher_only"})
        actions.append({"action": "export_teacher_pack", "payload": {"course_id": course["id"]}, "risk": "low", "default": "enabled"})
        audit = self.auditor.run(course, {"actions": actions, "self_review": self_review.payload})
        results.append(audit)
        return results
