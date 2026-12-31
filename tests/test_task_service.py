from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database.connection import Base
from app.database.models import Task  # noqa: F401
from app.schemas.task import TaskCreateRequest, TaskStatusUpdate
from app.services import task_service

engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)


def setup_function():
    Base.metadata.create_all(bind=engine)


def teardown_function():
    Base.metadata.drop_all(bind=engine)


def test_create_task():
    db = TestingSessionLocal()

    task_data = TaskCreateRequest(
        title="Test AI Code Review",
        description="Test task creation.",
        repository_url="https://github.com/example/repo",
        issue_url="https://github.com/example/repo/issues/1",
    )

    task = task_service.create_task(db, task_data)

    assert task.id is not None
    assert task.title == "Test AI Code Review"
    assert task.status == "pending"

    db.close()


def test_get_all_tasks():
    db = TestingSessionLocal()

    task_data = TaskCreateRequest(
        title="Test Task",
        description="Test task listing.",
        repository_url="https://github.com/example/repo",
    )

    task_service.create_task(db, task_data)

    tasks = task_service.get_all_tasks(db)

    assert len(tasks) == 1
    assert tasks[0].title == "Test Task"

    db.close()


def test_get_task():
    db = TestingSessionLocal()

    task_data = TaskCreateRequest(
        title="Test Task",
        description="Test task retrieval.",
        repository_url="https://github.com/example/repo",
    )

    created_task = task_service.create_task(db, task_data)

    task = task_service.get_task(db, created_task.id)

    assert task is not None
    assert task.id == created_task.id

    db.close()


def test_update_task_status():
    db = TestingSessionLocal()

    task_data = TaskCreateRequest(
        title="Test Task",
        description="Test task status update.",
        repository_url="https://github.com/example/repo",
    )

    task = task_service.create_task(db, task_data)

    update = TaskStatusUpdate(status="analyzing")

    updated_task = task_service.update_task_status(db, task, update)

    assert updated_task.status == "analyzing"

    db.close()


def test_delete_task():
    db = TestingSessionLocal()

    task_data = TaskCreateRequest(
        title="Test Task",
        description="Test task deletion.",
        repository_url="https://github.com/example/repo",
    )

    task = task_service.create_task(db, task_data)

    task_service.delete_task(db, task)

    deleted_task = task_service.get_task(db, task.id)

    assert deleted_task is None

    db.close()
