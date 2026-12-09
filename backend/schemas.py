
from typing import Literal

from pydantic import (
    BaseModel,
    Field,
    ConfigDict,
    field_validator,
    model_validator
)


class GoalRequest(BaseModel):
    goal: str = Field(min_length=10, max_length=2000)

    @field_validator("goal", mode="before")
    @classmethod
    def validate_goal(cls, value):
        if not isinstance(value, str):
            raise ValueError("Goal must be text")

        value = value.strip()

        if len(value.split()) < 3:
            raise ValueError(
                "Please provide a clear and detailed goal"
            )

        return value


class Task(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: int = Field(gt=0)
    title: str = Field(min_length=1)
    description: str = Field(min_length=1)
    estimated_hours: float = Field(gt=0)
    priority: Literal["High", "Medium", "Low"]
    difficulty: Literal["Easy", "Medium", "Hard"]
    dependencies: list[int]
    subtasks: list[str] = Field(min_length=1)

    @field_validator("title", "description")
    @classmethod
    def validate_text(cls, value):
        if not value.strip():
            raise ValueError("Text cannot be empty")
        return value.strip()

    @field_validator("subtasks")
    @classmethod
    def validate_subtasks(cls, values):
        if any(not value.strip() for value in values):
            raise ValueError("Subtasks cannot be empty")
        return [value.strip() for value in values]


class TaskPlan(BaseModel):
    model_config = ConfigDict(extra="forbid")

    goal: str
    tasks: list[Task] = Field(min_length=1, max_length=15)

    @model_validator(mode="after")
    def validate_dependencies(self):
        completed_ids = set()

        for task in self.tasks:

            if task.id in completed_ids:
                raise ValueError("Duplicate task ID")

            if len(task.dependencies) != len(set(task.dependencies)):
                raise ValueError("Duplicate dependencies")

            for dependency in task.dependencies:
                if dependency not in completed_ids:
                    raise ValueError(
                        f"Invalid dependency in task {task.id}"
                    )

            completed_ids.add(task.id)

        return self
