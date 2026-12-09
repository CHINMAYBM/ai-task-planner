
import json
from unittest.mock import patch, MagicMock

import pytest
from google.genai import errors

from services.ai_service import (
    generate_task_plan,
    AIServiceError,
    UnclearGoalError
)

GOAL = "Build an e-commerce website"


def create_valid_plan():
    return {
        "goal": GOAL,
        "tasks": [
            {
                "id": 1,
                "title": "Requirement Analysis",
                "description": "Identify requirements",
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
                "description": "Develop backend services",
                "estimated_hours": 5,
                "priority": "High",
                "difficulty": "Medium",
                "dependencies": [1],
                "subtasks": [
                    "Create APIs",
                    "Implement business logic"
                ]
            }
        ]
    }


@pytest.fixture
def mock_gemini():
    with patch(
        "services.ai_service.genai.Client"
    ) as mock_client:

        client_instance = mock_client.return_value

        yield client_instance


def set_mock_response(mock_gemini, text):
    response = MagicMock()
    response.text = text

    mock_gemini.models.generate_content.return_value = (
        response
    )


def test_successful_ai_response(mock_gemini):
    set_mock_response(
        mock_gemini,
        json.dumps(create_valid_plan())
    )

    result = generate_task_plan(GOAL)

    assert result.goal == GOAL
    assert len(result.tasks) == 2
    assert result.tasks[1].dependencies == [1]

    mock_gemini.models.generate_content.assert_called_once()
    mock_gemini.close.assert_called_once()


def test_malformed_json(mock_gemini):
    set_mock_response(
        mock_gemini,
        "{invalid json response"
    )

    with pytest.raises(
        AIServiceError,
        match="invalid task plan"
    ):
        generate_task_plan(GOAL)

    mock_gemini.close.assert_called_once()


@pytest.mark.parametrize("empty_response", ["", None])
def test_empty_ai_response(
    mock_gemini,
    empty_response
):
    set_mock_response(
        mock_gemini,
        empty_response
    )

    with pytest.raises(
        AIServiceError,
        match="empty response"
    ):
        generate_task_plan(GOAL)


def test_invalid_ai_schema(mock_gemini):
    set_mock_response(
        mock_gemini,
        json.dumps({
            "goal": GOAL,
            "tasks": [
                {"id": 1}
            ]
        })
    )

    with pytest.raises(AIServiceError):
        generate_task_plan(GOAL)


def test_invalid_ai_dependencies(mock_gemini):
    plan = create_valid_plan()

    plan["tasks"][1]["dependencies"] = [99]

    set_mock_response(
        mock_gemini,
        json.dumps(plan)
    )

    with pytest.raises(AIServiceError):
        generate_task_plan(GOAL)


def test_duplicate_ai_task_ids(mock_gemini):
    plan = create_valid_plan()

    plan["tasks"][1]["id"] = 1

    set_mock_response(
        mock_gemini,
        json.dumps(plan)
    )

    with pytest.raises(AIServiceError):
        generate_task_plan(GOAL)


def test_unclear_goal_response(mock_gemini):
    set_mock_response(
        mock_gemini,
        json.dumps({
            "error": "Please provide a clearer goal"
        })
    )

    with pytest.raises(UnclearGoalError):
        generate_task_plan(GOAL)


def test_changed_goal_response(mock_gemini):
    plan = create_valid_plan()

    plan["goal"] = "Build a mobile application"

    set_mock_response(
        mock_gemini,
        json.dumps(plan)
    )

    with pytest.raises(
        AIServiceError,
        match="different goal"
    ):
        generate_task_plan(GOAL)


def test_gemini_api_failure(mock_gemini):
    mock_gemini.models.generate_content.side_effect = (
        errors.ClientError(
            429,
            {
                "error": {
                    "code": 429,
                    "message": "Rate limit exceeded",
                    "status": "RESOURCE_EXHAUSTED"
                }
            }
        )
    )

    with pytest.raises(
        AIServiceError,
        match="currently unavailable"
    ):
        generate_task_plan(GOAL)

    mock_gemini.close.assert_called_once()
