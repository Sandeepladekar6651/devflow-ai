from datetime import datetime, timezone
from uuid import uuid4

import pytest
from pydantic import ValidationError

from app.schemas.task import TaskCreateRequest, TaskResponse


def test_valid_task_request():
    task = TaskCreateRequest(
        title="Implement login feature",
        description="Add user login functionality to the application.",
        repository_url="https://github.com/example/project",
    )

    assert task.title == "Implement login feature"
    assert str(task.repository_url).startswith("https://github.com/")


def test_task_request_with_invalid_title():
    with pytest.raises(ValidationError):
        TaskCreateRequest(
            title="AI",
            description="Add user login functionality.",
            repository_url="https://github.com/example/project",
        )


def test_task_request_with_invalid_repository_url():
    with pytest.raises(ValidationError):
        TaskCreateRequest(
            title="Implement login feature",
            description="Add user login functionality.",
            repository_url="not-a-valid-url",
        )


def test_valid_task_response():
    task = TaskResponse(
        id=uuid4(),
        title="Implement login feature",
        description="Add user login functionality.",
        repository_url="https://github.com/example/project",
        status="pending",
        created_at=datetime.now(timezone.utc),
    )

    assert task.status == "pending"


def test_invalid_task_status():
    with pytest.raises(ValidationError):
        TaskResponse(
            id=uuid4(),
            title="Implement login feature",
            description="Add user login functionality.",
            repository_url="https://github.com/example/project",
            status="unknown",
            created_at=datetime.now(timezone.utc),
        )
