from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy.orm import Session

from app.database.models import TaskExecution


def calculate_duration(started_at: datetime, completed_at: datetime) -> float:
    """Calculate execution duration in seconds."""

    if started_at.tzinfo is None:
        started_at = started_at.replace(tzinfo=timezone.utc)

    if completed_at.tzinfo is None:
        completed_at = completed_at.replace(tzinfo=timezone.utc)

    duration = (completed_at - started_at).total_seconds()

    return max(duration, 0.0)


def create_execution(db: Session, task_id: str):
    previous_attempts = (
        db.query(TaskExecution).filter(TaskExecution.task_id == task_id).count()
    )

    new_execution = TaskExecution(
        id=str(uuid4()),
        task_id=task_id,
        attempt_number=previous_attempts + 1,
        status="running",
        started_at=datetime.now(timezone.utc),
    )

    db.add(new_execution)
    db.commit()
    db.refresh(new_execution)

    return new_execution


def complete_execution(
    db: Session,
    execution: TaskExecution,
    output: str | None = None,
):
    completed_at = datetime.now(timezone.utc)

    execution.status = "completed"
    execution.completed_at = completed_at
    execution.output = output
    execution.duration_seconds = calculate_duration(
        execution.started_at,
        completed_at,
    )

    db.commit()
    db.refresh(execution)

    return execution


def fail_execution(
    db: Session,
    execution: TaskExecution,
    error_message: str,
    output: str | None = None,
):
    completed_at = datetime.now(timezone.utc)

    execution.status = "failed"
    execution.completed_at = completed_at
    execution.error_message = error_message
    execution.output = output
    execution.duration_seconds = calculate_duration(
        execution.started_at,
        completed_at,
    )

    db.commit()
    db.refresh(execution)

    return execution


def get_task_executions(db: Session, task_id: str):
    return (
        db.query(TaskExecution)
        .filter(TaskExecution.task_id == task_id)
        .order_by(TaskExecution.attempt_number)
        .all()
    )
