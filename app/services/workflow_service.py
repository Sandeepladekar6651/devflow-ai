from sqlalchemy.orm import Session

from app.services import execution_service


def start_workflow(db: Session, task_id: str):
    """Create an execution record when a workflow starts."""
    return execution_service.create_execution(db, task_id)


def complete_workflow(db: Session, execution):
    """Mark an execution as completed."""
    return execution_service.complete_execution(db, execution)


def fail_workflow(db: Session, execution, error_message: str):
    """Mark an execution as failed."""
    return execution_service.fail_execution(
        db,
        execution,
        error_message,
    )
