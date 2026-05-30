from app.services.policies import preflight_action


def test_unknown_action_is_blocked_for_real_write():
    result = preflight_action("unknown_action", "mock", dry_run=False)
    assert result["ok"] is False
    assert result["blocking_reasons"]


def test_grade_update_has_high_risk_policy():
    result = preflight_action("update_grade", "mock", dry_run=True)
    assert result["ok"] is True
    assert result["policy"]["risk"] == "high"


def test_no_lms_blocks_lms_actions():
    result = preflight_action("publish_assignment", "no_lms", dry_run=True)
    assert result["ok"] is False
    assert "Modo sin LMS" in result["blocking_reasons"][0]


def test_export_teacher_pack_allowed_no_lms():
    result = preflight_action("export_teacher_pack", "no_lms", dry_run=False)
    assert result["ok"] is True
    assert result["policy"]["risk"] == "low"
