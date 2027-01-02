from sqlalchemy.orm import Session

from app.services import execution_service


def start_workflow(db: Session, task_id: str):
    """Create an execution record when a workflow starts."""
    return execution_service.create_execution(db, task_id)


def complete_workflow(
    db: Session,
    execution,
    output: str | None = None,
):
    """Mark an execution as completed and save its output."""
    return execution_service.complete_execution(db, execution, output)


def fail_workflow(
    db: Session,
    execution,
    error_message: str,
    output: str | None = None,
):
    """Mark an execution as failed and save its error details."""
    return execution_service.fail_execution(
        db,
        execution,
        error_message,
        output,
    )
