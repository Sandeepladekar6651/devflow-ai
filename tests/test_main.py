from fastapi.testclient import TestClient

from app.config import settings
from app.database.connection import get_db
from app.main import app
from app.services import execution_service

API_HEADERS = {"X-API-Key": settings.api_key}

client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Welcome to DevFlow AI",
        "app_name": "DevFlow AI",
        "version": "0.1.0",
    }


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "application": "DevFlow AI",
    }


def test_invalid_endpoint():
    response = client.get("/invalid")

    assert response.status_code == 404
    assert response.json()["success"] is False
    assert response.json()["error"]["message"] == "Not Found"


def test_create_task():
    response = client.post(
        "/tasks",
        json={
            "title": "Implement login feature",
            "description": "Add user login functionality to the application.",
            "repository_url": "https://github.com/example/project",
        },
        headers=API_HEADERS,
    )

    assert response.status_code == 201

    data = response.json()

    assert data["title"] == "Implement login feature"
    assert data["status"] == "pending"
    assert data["id"] is not None
    assert data["created_at"] is not None


def test_create_task_with_invalid_title():
    response = client.post(
        "/tasks",
        json={
            "title": "AI",
            "description": "Add user login functionality.",
            "repository_url": "https://github.com/example/project",
        },
        headers=API_HEADERS,
    )

    assert response.status_code == 422
    assert response.json()["success"] is False
    assert response.json()["error"]["message"] == "Request validation failed"
    assert response.json()["error"]["details"] is not None


def test_create_task_with_invalid_repository_url():
    response = client.post(
        "/tasks",
        json={
            "title": "Implement login feature",
            "description": "Add user login functionality.",
            "repository_url": "invalid-url",
        },
        headers=API_HEADERS,
    )

    assert response.status_code == 422
    assert response.json()["success"] is False
    assert response.json()["error"]["message"] == "Request validation failed"
    assert response.json()["error"]["details"] is not None


def test_get_all_tasks():
    client.post(
        "/tasks",
        json={
            "title": "Implement login feature",
            "description": "Add user login functionality.",
            "repository_url": "https://github.com/example/project",
        },
        headers=API_HEADERS,
    )

    response = client.get("/tasks", headers=API_HEADERS)

    assert response.status_code == 200
    assert isinstance(response.json(), list)
    assert any(task["title"] == "Implement login feature" for task in response.json())


def test_get_task_by_id():
    create_response = client.post(
        "/tasks",
        json={
            "title": "Implement search feature",
            "description": "Add search functionality to the application.",
            "repository_url": "https://github.com/example/project",
        },
        headers=API_HEADERS,
    )

    task_id = create_response.json()["id"]

    response = client.get(f"/tasks/{task_id}", headers=API_HEADERS)

    assert response.status_code == 200
    assert response.json()["id"] == task_id
    assert response.json()["status"] == "pending"


def test_get_nonexistent_task():
    response = client.get(
        "/tasks/00000000-0000-0000-0000-000000000000",
        headers=API_HEADERS,
    )

    assert response.status_code == 404
    assert response.json()["success"] is False
    assert response.json()["error"]["message"] == "Task not found"


def test_update_task_status():
    create_response = client.post(
        "/tasks",
        json={
            "title": "Implement login feature",
            "description": "Add user login functionality.",
            "repository_url": "https://github.com/example/project",
        },
        headers=API_HEADERS,
    )

    task_id = create_response.json()["id"]

    response = client.patch(
        f"/tasks/{task_id}/status",
        json={"status": "analyzing"},
        headers=API_HEADERS,
    )

    assert response.status_code == 200
    assert response.json()["status"] == "analyzing"


def test_update_task_with_invalid_status():
    create_response = client.post(
        "/tasks",
        json={
            "title": "Implement login feature",
            "description": "Add user login functionality.",
            "repository_url": "https://github.com/example/project",
        },
        headers=API_HEADERS,
    )

    task_id = create_response.json()["id"]

    response = client.patch(
        f"/tasks/{task_id}/status",
        json={"status": "in_progress"},
        headers=API_HEADERS,
    )

    assert response.status_code == 422
    assert response.json()["success"] is False
    assert response.json()["error"]["message"] == "Request validation failed"
    assert response.json()["error"]["details"] is not None


def test_update_nonexistent_task_status():
    response = client.patch(
        "/tasks/00000000-0000-0000-0000-000000000000/status",
        json={"status": "completed"},
        headers=API_HEADERS,
    )

    assert response.status_code == 404
    assert response.json()["success"] is False
    assert response.json()["error"]["message"] == "Task not found"


def test_delete_task():
    create_response = client.post(
        "/tasks",
        json={
            "title": "Implement login feature",
            "description": "Add user login functionality.",
            "repository_url": "https://github.com/example/project",
        },
        headers=API_HEADERS,
    )

    task_id = create_response.json()["id"]

    response = client.delete(
        f"/tasks/{task_id}",
        headers=API_HEADERS,
    )

    assert response.status_code == 204
    assert response.content == b""

    get_response = client.get(
        f"/tasks/{task_id}",
        headers=API_HEADERS,
    )

    assert get_response.status_code == 404


def test_delete_nonexistent_task():
    response = client.delete(
        "/tasks/00000000-0000-0000-0000-000000000000",
        headers=API_HEADERS,
    )

    assert response.status_code == 404
    assert response.json()["success"] is False
    assert response.json()["error"]["message"] == "Task not found"


def test_get_tasks_with_pagination():
    for number in range(3):
        client.post(
            "/tasks",
            json={
                "title": f"Development task {number}",
                "description": "Implement a new application feature.",
                "repository_url": "https://github.com/example/project",
            },
            headers=API_HEADERS,
        )

    first_page = client.get(
        "/tasks?skip=0&limit=2",
        headers=API_HEADERS,
    )
    second_page = client.get(
        "/tasks?skip=2&limit=2",
        headers=API_HEADERS,
    )

    assert first_page.status_code == 200
    assert second_page.status_code == 200

    assert len(first_page.json()) == 2
    assert len(second_page.json()) == 1

    first_ids = {task["id"] for task in first_page.json()}
    second_ids = {task["id"] for task in second_page.json()}

    assert first_ids.isdisjoint(second_ids)


def test_get_tasks_with_invalid_pagination():
    response = client.get(
        "/tasks?skip=-1",
        headers=API_HEADERS,
    )

    assert response.status_code == 422


# API authentication tests


def test_task_endpoint_without_api_key():
    response = client.get("/tasks")

    assert response.status_code == 401
    assert response.json()["error"]["message"] == "Missing API key."


def test_task_endpoint_with_invalid_api_key():
    response = client.get(
        "/tasks",
        headers={"X-API-Key": "invalid-api-key"},
    )

    assert response.status_code == 401
    assert response.json()["error"]["message"] == "Invalid API key."


def test_task_endpoint_with_valid_api_key():
    response = client.get(
        "/tasks",
        headers=API_HEADERS,
    )

    assert response.status_code == 200


# Task execution history API tests


def test_get_task_execution_history():
    create_response = client.post(
        "/tasks",
        json={
            "title": "Implement login feature",
            "description": "Add user login functionality.",
            "repository_url": "https://github.com/example/project",
        },
        headers=API_HEADERS,
    )

    task_id = create_response.json()["id"]

    db_generator = app.dependency_overrides[get_db]()
    db = next(db_generator)

    try:
        first = execution_service.create_execution(db, task_id)
        execution_service.fail_execution(
            db,
            first,
            "Tests failed",
            output="Test execution stopped",
        )

        second = execution_service.create_execution(db, task_id)
        execution_service.complete_execution(
            db,
            second,
            output="Code completed successfully",
        )
    finally:
        db_generator.close()

    response = client.get(
        f"/tasks/{task_id}/executions",
        headers=API_HEADERS,
    )

    assert response.status_code == 200

    executions = response.json()

    assert len(executions) == 2

    # First execution: failed
    assert executions[0]["attempt_number"] == 1
    assert executions[0]["status"] == "failed"
    assert executions[0]["error_message"] == "Tests failed"
    assert executions[0]["output"] == "Test execution stopped"
    assert executions[0]["duration_seconds"] is not None
    assert executions[0]["duration_seconds"] >= 0

    # Second execution: completed
    assert executions[1]["attempt_number"] == 2
    assert executions[1]["status"] == "completed"
    assert executions[1]["error_message"] is None
    assert executions[1]["output"] == "Code completed successfully"
    assert executions[1]["duration_seconds"] is not None
    assert executions[1]["duration_seconds"] >= 0


def test_get_empty_task_execution_history():
    create_response = client.post(
        "/tasks",
        json={
            "title": "Implement search feature",
            "description": "Add search functionality.",
            "repository_url": "https://github.com/example/project",
        },
        headers=API_HEADERS,
    )

    task_id = create_response.json()["id"]

    response = client.get(
        f"/tasks/{task_id}/executions",
        headers=API_HEADERS,
    )

    assert response.status_code == 200
    assert response.json() == []


def test_get_nonexistent_task_execution_history():
    response = client.get(
        "/tasks/00000000-0000-0000-0000-000000000000/executions",
        headers=API_HEADERS,
    )

    assert response.status_code == 404
    assert response.json()["success"] is False
    assert response.json()["error"]["message"] == "Task not found"


def test_task_execution_history_without_api_key():
    response = client.get("/tasks/00000000-0000-0000-0000-000000000000/executions")

    assert response.status_code == 401
    assert response.json()["error"]["message"] == "Missing API key."


# Start task execution API tests


def test_start_task_execution():
    create_response = client.post(
        "/tasks",
        json={
            "title": "Implement login feature",
            "description": "Add user login functionality.",
            "repository_url": "https://github.com/example/project",
        },
        headers=API_HEADERS,
    )

    task_id = create_response.json()["id"]

    response = client.post(
        f"/tasks/{task_id}/execute",
        headers=API_HEADERS,
    )

    assert response.status_code == 201

    execution = response.json()

    assert execution["task_id"] == task_id
    assert execution["attempt_number"] == 1
    assert execution["status"] == "running"
    assert execution["completed_at"] is None


def test_start_execution_for_nonexistent_task():
    response = client.post(
        "/tasks/00000000-0000-0000-0000-000000000000/execute",
        headers=API_HEADERS,
    )

    assert response.status_code == 404
    assert response.json()["error"]["message"] == "Task not found"


def test_start_execution_without_api_key():
    response = client.post(
        "/tasks/00000000-0000-0000-0000-000000000000/execute",
    )

    assert response.status_code == 401
    assert response.json()["error"]["message"] == "Missing API key."
