from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database.connection import Base
from app.database.models import Task, TaskExecution  # noqa: F401
from app.schemas.task import TaskCreateRequest
from app.services import execution_service, task_service


def setup_function():
    global engine, db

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

    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()


def teardown_function():
    db.close()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def create_test_task():
    task_data = TaskCreateRequest(
        title="Test task",
        description="Test execution tracking",
        repository_url="https://github.com/example/test-repo",
    )

    return task_service.create_task(db, task_data)


def test_create_execution():
    task = create_test_task()

    execution = execution_service.create_execution(db, task.id)

    assert execution.task_id == task.id
    assert execution.attempt_number == 1
    assert execution.status == "running"
    assert execution.output is None
    assert execution.duration_seconds is None


def test_complete_execution():
    task = create_test_task()
    execution = execution_service.create_execution(db, task.id)

    result = execution_service.complete_execution(
        db,
        execution,
        output="Code generated successfully",
    )

    assert result.status == "completed"
    assert result.completed_at is not None
    assert result.output == "Code generated successfully"
    assert result.duration_seconds is not None
    assert result.duration_seconds >= 0


def test_fail_execution():
    task = create_test_task()
    execution = execution_service.create_execution(db, task.id)

    result = execution_service.fail_execution(
        db,
        execution,
        "Tests failed",
        output="Test execution stopped",
    )

    assert result.status == "failed"
    assert result.error_message == "Tests failed"
    assert result.completed_at is not None
    assert result.output == "Test execution stopped"
    assert result.duration_seconds is not None
    assert result.duration_seconds >= 0


def test_execution_attempt_numbers():
    task = create_test_task()

    first = execution_service.create_execution(db, task.id)
    second = execution_service.create_execution(db, task.id)
    third = execution_service.create_execution(db, task.id)

    assert first.attempt_number == 1
    assert second.attempt_number == 2
    assert third.attempt_number == 3


def test_get_task_executions():
    task = create_test_task()

    execution_service.create_execution(db, task.id)
    execution_service.create_execution(db, task.id)

    executions = execution_service.get_task_executions(db, task.id)

    assert len(executions) == 2
    assert executions[0].attempt_number == 1
    assert executions[1].attempt_number == 2
