from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database.connection import Base
from app.database.models import Task
from app.services import workflow_service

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


def create_test_task(db):
    task = Task(
        id="test-task-123",
        title="Test task",
        description="Test workflow execution",
        repository_url="https://github.com/example/project",
        status="pending",
    )

    db.add(task)
    db.commit()

    return task


def test_start_workflow():
    db = TestingSessionLocal()

    try:
        task = create_test_task(db)

        execution = workflow_service.start_workflow(db, task.id)

        assert execution.task_id == task.id
        assert execution.attempt_number == 1
        assert execution.status == "running"
        assert execution.completed_at is None
        assert execution.output is None
        assert execution.duration_seconds is None

    finally:
        db.close()


def test_complete_workflow():
    db = TestingSessionLocal()

    try:
        task = create_test_task(db)
        execution = workflow_service.start_workflow(db, task.id)

        result = workflow_service.complete_workflow(
            db,
            execution,
            output="Workflow completed successfully",
        )

        assert result.status == "completed"
        assert result.completed_at is not None
        assert result.output == "Workflow completed successfully"
        assert result.duration_seconds is not None
        assert result.duration_seconds >= 0

    finally:
        db.close()


def test_fail_workflow():
    db = TestingSessionLocal()

    try:
        task = create_test_task(db)
        execution = workflow_service.start_workflow(db, task.id)

        result = workflow_service.fail_workflow(
            db,
            execution,
            "Agent execution failed",
            output="Agent stopped during testing",
        )

        assert result.status == "failed"
        assert result.completed_at is not None
        assert result.error_message == "Agent execution failed"
        assert result.output == "Agent stopped during testing"
        assert result.duration_seconds is not None
        assert result.duration_seconds >= 0

    finally:
        db.close()
