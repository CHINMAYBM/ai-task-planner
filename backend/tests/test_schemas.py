
import pytest
from pydantic import ValidationError

from schemas import GoalRequest, TaskPlan


def create_task(task_id=1, dependencies=None):
    return {
        "id": task_id,
        "title": "Requirement Analysis",
        "description": "Identify project requirements",
        "estimated_hours": 2,
        "priority": "High",
        "difficulty": "Easy",
        "dependencies": dependencies or [],
        "subtasks": [
            "Collect requirements",
            "Define project scope"
        ]
    }


def test_valid_goal():
    request = GoalRequest(
        goal="Build an e-commerce website"
    )

    assert request.goal == "Build an e-commerce website"


@pytest.mark.parametrize(
    "goal",
    ["", "   ", "Hi", "Hello World", None, 123]
)
def test_invalid_goal(goal):
    with pytest.raises(ValidationError):
        GoalRequest(goal=goal)


def test_goal_whitespace_removal():
    request = GoalRequest(
        goal="   Build a website   "
    )

    assert request.goal == "Build a website"


def test_valid_task_plan():
    plan = TaskPlan.model_validate({
        "goal": "Build a website",
        "tasks": [
            create_task(1),
            create_task(2, [1])
        ]
    })

    assert len(plan.tasks) == 2
    assert plan.tasks[1].dependencies == [1]


def test_duplicate_task_ids():
    with pytest.raises(ValidationError):
        TaskPlan.model_validate({
            "goal": "Build a website",
            "tasks": [
                create_task(1),
                create_task(1)
            ]
        })


def test_invalid_dependency():
    with pytest.raises(ValidationError):
        TaskPlan.model_validate({
            "goal": "Build a website",
            "tasks": [
                create_task(1, [99])
            ]
        })


def test_circular_dependency():
    with pytest.raises(ValidationError):
        TaskPlan.model_validate({
            "goal": "Build a website",
            "tasks": [
                create_task(1, [2]),
                create_task(2, [1])
            ]
        })


def test_self_dependency():
    with pytest.raises(ValidationError):
        TaskPlan.model_validate({
            "goal": "Build a website",
            "tasks": [
                create_task(1, [1])
            ]
        })


def test_invalid_priority():
    task = create_task()
    task["priority"] = "Critical"

    with pytest.raises(ValidationError):
        TaskPlan.model_validate({
            "goal": "Build a website",
            "tasks": [task]
        })


def test_negative_estimated_hours():
    task = create_task()
    task["estimated_hours"] = -5

    with pytest.raises(ValidationError):
        TaskPlan.model_validate({
            "goal": "Build a website",
            "tasks": [task]
        })


def test_empty_subtasks():
    task = create_task()
    task["subtasks"] = []

    with pytest.raises(ValidationError):
        TaskPlan.model_validate({
            "goal": "Build a website",
            "tasks": [task]
        })


def test_empty_task_plan():
    with pytest.raises(ValidationError):
        TaskPlan.model_validate({
            "goal": "Build a website",
            "tasks": []
        })
