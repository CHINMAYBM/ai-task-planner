
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from main import app
from schemas import TaskPlan
from services.ai_service import (
    AIServiceError,
    UnclearGoalError
)

client = TestClient(app)

SAMPLE_GOAL = "Build an e-commerce website"

SAMPLE_PLAN = {
    "goal": SAMPLE_GOAL,
    "tasks": [
        {
            "id": 1,
            "title": "Requirement Analysis",
            "description": "Identify project requirements",
            "estimated_hours": 2,
            "priority": "High",
            "difficulty": "Easy",
            "dependencies": [],
            "subtasks": [
                "Collect requirements",
                "Define project scope"
            ]
        },
        {
            "id": 2,
            "title": "Backend Development",
            "description": "Develop backend APIs",
            "estimated_hours": 5,
            "priority": "High",
            "difficulty": "Medium",
            "dependencies": [1],
            "subtasks": [
                "Create API endpoints",
                "Implement business logic"
            ]
        }
    ]
}


def test_home_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert "message" in response.json()


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_generate_valid_plan():
    with patch(
        "main.generate_task_plan",
        return_value=TaskPlan.model_validate(SAMPLE_PLAN)
    ) as mock_generate:

        response = client.post(
            "/api/plan",
            json={"goal": SAMPLE_GOAL}
        )

        assert response.status_code == 200

        data = response.json()

        assert data["goal"] == SAMPLE_GOAL
        assert len(data["tasks"]) == 2
        assert data["tasks"][1]["dependencies"] == [1]

        mock_generate.assert_called_once_with(SAMPLE_GOAL)


@pytest.mark.parametrize(
    "payload",
    [
        {"goal": ""},
        {"goal": "   "},
        {"goal": "Hi"},
        {"goal": "Hello World"},
        {"goal": None},
        {"goal": 123},
        {}
    ]
)
def test_invalid_goal(payload):
    with patch("main.generate_task_plan") as mock_generate:

        response = client.post(
            "/api/plan",
            json=payload
        )

        assert response.status_code == 422
        mock_generate.assert_not_called()


def test_unclear_goal():
    with patch(
        "main.generate_task_plan",
        side_effect=UnclearGoalError(
            "Please provide a clearer goal"
        )
    ):
        response = client.post(
            "/api/plan",
            json={"goal": "Do something good"}
        )

        assert response.status_code == 422
        assert "clearer goal" in response.json()["detail"]


def test_ai_service_failure():
    with patch(
        "main.generate_task_plan",
        side_effect=AIServiceError(
            "AI service is currently unavailable"
        )
    ):
        response = client.post(
            "/api/plan",
            json={"goal": SAMPLE_GOAL}
        )

        assert response.status_code == 502
        assert "unavailable" in response.json()["detail"]


def test_unexpected_server_error():
    with patch(
        "main.generate_task_plan",
        side_effect=RuntimeError("Unexpected failure")
    ):
        response = client.post(
            "/api/plan",
            json={"goal": SAMPLE_GOAL}
        )

        assert response.status_code == 500

        assert response.json()["detail"] == (
            "An unexpected server error occurred"
        )


def test_invalid_http_method():
    response = client.get("/api/plan")

    assert response.status_code == 405


def test_unknown_endpoint():
    response = client.get("/unknown")

    assert response.status_code == 404
