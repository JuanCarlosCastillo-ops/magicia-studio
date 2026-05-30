from app.services.capabilities import get_connector_capability, get_capabilities


def test_capability_matrix_contains_core_connectors():
    matrix = get_capabilities()
    assert "no_lms" in matrix
    assert "moodle" in matrix
    assert "canvas" in matrix
    assert "classroom" in matrix
    assert "microsoft_graph" in matrix


def test_canvas_supports_assignment_publish():
    assert get_connector_capability("canvas", "publish_assignment") == "supported"


def test_no_lms_blocks_write_by_design():
    assert get_connector_capability("no_lms", "publish_assignment") == "disabled_by_design"
    assert get_connector_capability("no_lms", "export_teacher_pack") == "supported"
