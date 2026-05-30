from app.agents.grading_agent import GradingAgent


def test_weighted_average():
    result = GradingAgent.calculate_weighted_average([
        {"name": "tareas", "weight": 30, "score": 90},
        {"name": "proyecto", "weight": 30, "score": 80},
        {"name": "examen", "weight": 40, "score": 70},
    ])
    assert result["final_score"] == 79.0
    assert result["total_weight"] == 100
