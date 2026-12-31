import logging
import time
from datetime import datetime, timezone
from uuid import UUID, uuid4

from fastapi import Depends, FastAPI, HTTPException, Query, Request, Response, status

from app.config import settings
from app.core.exception_handlers import register_exception_handlers
from app.core.logging_config import configure_logging
from app.core.security import verify_api_key
from app.schemas.error import ErrorResponse
from app.schemas.task import TaskCreateRequest, TaskResponse, TaskStatusUpdate

configure_logging()

logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.app_name,
    description="Multi-Agent Autonomous Software Development and Code Review Platform",
    version="0.1.0",
)

register_exception_handlers(app)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.perf_counter()

    try:
        response = await call_next(request)

        process_time = time.perf_counter() - start_time

        logger.info(
            "%s %s | Status: %s | Time: %.4f seconds",
            request.method,
            request.url.path,
            response.status_code,
            process_time,
        )

        return response

    except Exception:
        logger.exception(
            "Request failed: %s %s",
            request.method,
            request.url.path,
        )
        raise


task_store: dict[UUID, TaskResponse] = {}


@app.get("/")
def root():
    return {
        "message": "Welcome to DevFlow AI",
        "app_name": settings.app_name,
        "version": "0.1.0",
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": settings.app_name,
    }


@app.post(
    "/tasks",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_api_key)],
    responses={
        401: {
            "model": ErrorResponse,
            "description": "Missing or invalid API key.",
        },
        404: {
            "model": ErrorResponse,
            "description": "Task not found.",
        },
        422: {
            "model": ErrorResponse,
            "description": "Request validation failed.",
        },
    },
)
def create_task(task: TaskCreateRequest):
    new_task = TaskResponse(
        id=uuid4(),
        title=task.title,
        description=task.description,
        repository_url=task.repository_url,
        issue_url=task.issue_url,
        status="pending",
        created_at=datetime.now(timezone.utc),
    )

    task_store[new_task.id] = new_task

    return new_task


@app.get(
    "/tasks",
    response_model=list[TaskResponse],
    dependencies=[Depends(verify_api_key)],
    responses={
        401: {
            "model": ErrorResponse,
            "description": "Missing or invalid API key.",
        },
        404: {
            "model": ErrorResponse,
            "description": "Task not found.",
        },
        422: {
            "model": ErrorResponse,
            "description": "Request validation failed.",
        },
    },
)
def get_all_tasks(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
):
    tasks = list(task_store.values())

    return tasks[skip : skip + limit]


@app.get(
    "/tasks/{task_id}",
    response_model=TaskResponse,
    dependencies=[Depends(verify_api_key)],
    responses={
        401: {
            "model": ErrorResponse,
            "description": "Missing or invalid API key.",
        },
        404: {
            "model": ErrorResponse,
            "description": "Task not found.",
        },
        422: {
            "model": ErrorResponse,
            "description": "Request validation failed.",
        },
    },
)
def get_task(task_id: UUID):
    task = task_store.get(task_id)

    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )

    return task


@app.patch(
    "/tasks/{task_id}/status",
    response_model=TaskResponse,
    dependencies=[Depends(verify_api_key)],
    responses={
        401: {
            "model": ErrorResponse,
            "description": "Missing or invalid API key.",
        },
        404: {
            "model": ErrorResponse,
            "description": "Task not found.",
        },
        422: {
            "model": ErrorResponse,
            "description": "Request validation failed.",
        },
    },
)
def update_task_status(task_id: UUID, update: TaskStatusUpdate):
    task = task_store.get(task_id)

    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )

    task.status = update.status

    return task


@app.delete(
    "/tasks/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(verify_api_key)],
    responses={
        401: {
            "model": ErrorResponse,
            "description": "Missing or invalid API key.",
        },
        404: {
            "model": ErrorResponse,
            "description": "Task not found.",
        },
        422: {
            "model": ErrorResponse,
            "description": "Request validation failed.",
        },
    },
)
def delete_task(task_id: UUID):
    task = task_store.get(task_id)

    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )

    del task_store[task_id]

    return Response(status_code=status.HTTP_204_NO_CONTENT)
