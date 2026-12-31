from fastapi.testclient import TestClient

from app.main import app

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
    )

    response = client.get("/tasks")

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
    )

    task_id = create_response.json()["id"]

    response = client.get(f"/tasks/{task_id}")

    assert response.status_code == 200
    assert response.json()["id"] == task_id
    assert response.json()["status"] == "pending"


def test_get_nonexistent_task():
    response = client.get("/tasks/00000000-0000-0000-0000-000000000000")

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
    )

    task_id = create_response.json()["id"]

    response = client.patch(
        f"/tasks/{task_id}/status",
        json={"status": "analyzing"},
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
    )

    task_id = create_response.json()["id"]

    response = client.patch(
        f"/tasks/{task_id}/status",
        json={"status": "in_progress"},
    )

    assert response.status_code == 422
    assert response.json()["success"] is False
    assert response.json()["error"]["message"] == "Request validation failed"
    assert response.json()["error"]["details"] is not None


def test_update_nonexistent_task_status():
    response = client.patch(
        "/tasks/00000000-0000-0000-0000-000000000000/status",
        json={"status": "completed"},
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
    )

    task_id = create_response.json()["id"]

    response = client.delete(f"/tasks/{task_id}")

    assert response.status_code == 204
    assert response.content == b""

    get_response = client.get(f"/tasks/{task_id}")

    assert get_response.status_code == 404


def test_delete_nonexistent_task():
    response = client.delete("/tasks/00000000-0000-0000-0000-000000000000")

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
        )

    first_page = client.get("/tasks?skip=0&limit=2")
    second_page = client.get("/tasks?skip=2&limit=2")

    assert first_page.status_code == 200
    assert second_page.status_code == 200

    assert len(first_page.json()) == 2
    assert len(second_page.json()) == 1

    first_ids = {task["id"] for task in first_page.json()}
    second_ids = {task["id"] for task in second_page.json()}

    assert first_ids.isdisjoint(second_ids)


def test_get_tasks_with_invalid_pagination():
    response = client.get("/tasks?skip=-1")

    assert response.status_code == 422
