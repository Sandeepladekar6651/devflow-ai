from datetime import datetime, timezone
from uuid import UUID, uuid4

from sqlalchemy.orm import Session

from app.database.models import Task
from app.schemas.task import TaskCreateRequest, TaskStatusUpdate


def create_task(db: Session, task_data: TaskCreateRequest):
    new_task = Task(
        id=str(uuid4()),
        title=task_data.title,
        description=task_data.description,
        repository_url=str(task_data.repository_url),
        issue_url=(str(task_data.issue_url) if task_data.issue_url else None),
        status="pending",
        created_at=datetime.now(timezone.utc),
    )

    db.add(new_task)
    db.commit()
    db.refresh(new_task)

    return new_task


def get_all_tasks(db: Session, skip: int = 0, limit: int = 10):
    return db.query(Task).offset(skip).limit(limit).all()


def get_task(db: Session, task_id: UUID):
    return db.query(Task).filter(Task.id == str(task_id)).first()


def update_task_status(
    db: Session,
    task: Task,
    update: TaskStatusUpdate,
):
    task.status = update.status

    db.commit()
    db.refresh(task)

    return task


def delete_task(db: Session, task: Task):
    db.delete(task)
    db.commit()
