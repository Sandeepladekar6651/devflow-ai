import logging
import time
from contextlib import asynccontextmanager
from uuid import UUID

from fastapi import Depends, FastAPI, HTTPException, Query, Request, Response, status
from sqlalchemy.orm import Session

from app.config import settings
from app.core.exception_handlers import register_exception_handlers
from app.core.logging_config import configure_logging
from app.core.security import verify_api_key
from app.database.connection import get_db
from app.database.init_db import init_db
from app.schemas.error import ErrorResponse
from app.schemas.execution import ExecutionResponse
from app.schemas.task import TaskCreateRequest, TaskResponse, TaskStatusUpdate
from app.services import execution_service, task_service, workflow_service

configure_logging()

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    logger.info("Database initialized successfully.")
    yield


app = FastAPI(
    title=settings.app_name,
    description="""
    DevFlow AI is a Multi-Agent Autonomous Software Development
    and Code Review Platform.

    It helps automate software development workflows using AI agents.

    Current capabilities:
    - Task creation and management
    - Task status tracking
    - Task execution history
    - API key authentication
    - Centralized error handling
    - SQLite database persistence
    """,
    version="0.1.0",
    openapi_tags=[
        {
            "name": "General",
            "description": "Application information and health checks.",
        },
        {
            "name": "Task Management",
            "description": (
                "Create, retrieve, update, and delete development tasks, "
                "and view their execution history."
            ),
        },
    ],
    lifespan=lifespan,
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


@app.get(
    "/",
    tags=["General"],
    summary="Get application information",
    description="Returns the application name, welcome message, and version.",
)
def root():
    return {
        "message": "Welcome to DevFlow AI",
        "app_name": settings.app_name,
        "version": "0.1.0",
    }


@app.get(
    "/health",
    tags=["General"],
    summary="Check application health",
    description="Checks whether the DevFlow AI API is running.",
)
def health_check():
    return {
        "status": "healthy",
        "application": settings.app_name,
    }


@app.post(
    "/tasks",
    tags=["Task Management"],
    summary="Create a new development task",
    description="Creates a development task with pending status.",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_api_key)],
    responses={
        401: {
            "model": ErrorResponse,
            "description": "Missing or invalid API key.",
        },
        422: {
            "model": ErrorResponse,
            "description": "Request validation failed.",
        },
    },
)
def create_task(
    task: TaskCreateRequest,
    db: Session = Depends(get_db),
):
    return task_service.create_task(db, task)


@app.get(
    "/tasks",
    tags=["Task Management"],
    summary="Get all development tasks",
    description="Returns development tasks with pagination.",
    response_model=list[TaskResponse],
    dependencies=[Depends(verify_api_key)],
    responses={
        401: {
            "model": ErrorResponse,
            "description": "Missing or invalid API key.",
        },
        422: {
            "model": ErrorResponse,
            "description": "Request validation failed.",
        },
    },
)
def get_all_tasks(
    skip: int = Query(default=0, ge=0, description="Number of tasks to skip."),
    limit: int = Query(
        default=10,
        ge=1,
        le=100,
        description="Maximum number of tasks to return.",
    ),
    db: Session = Depends(get_db),
):
    return task_service.get_all_tasks(db, skip, limit)


@app.get(
    "/tasks/{task_id}",
    tags=["Task Management"],
    summary="Get a task by ID",
    description="Retrieves a development task using its unique ID.",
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
            "description": "Invalid task ID.",
        },
    },
)
def get_task(
    task_id: UUID,
    db: Session = Depends(get_db),
):
    task = task_service.get_task(db, task_id)

    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )

    return task


@app.patch(
    "/tasks/{task_id}/status",
    tags=["Task Management"],
    summary="Update task status",
    description="Updates the status of an existing development task.",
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
            "description": "Invalid task ID or status.",
        },
    },
)
def update_task_status(
    task_id: UUID,
    update: TaskStatusUpdate,
    db: Session = Depends(get_db),
):
    task = task_service.get_task(db, task_id)

    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )

    return task_service.update_task_status(db, task, update)


@app.delete(
    "/tasks/{task_id}",
    tags=["Task Management"],
    summary="Delete a development task",
    description="Permanently deletes a development task using its ID.",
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
            "description": "Invalid task ID.",
        },
    },
)
def delete_task(
    task_id: UUID,
    db: Session = Depends(get_db),
):
    task = task_service.get_task(db, task_id)

    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )

    task_service.delete_task(db, task)

    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.get(
    "/tasks/{task_id}/executions",
    tags=["Task Management"],
    response_model=list[ExecutionResponse],
    summary="Get task execution history",
    description="Retrieves all execution attempts for a specific task.",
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
            "description": "Invalid task ID.",
        },
    },
)
def get_task_execution_history(
    task_id: UUID,
    db: Session = Depends(get_db),
):
    task = task_service.get_task(db, task_id)

    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )

    return execution_service.get_task_executions(db, str(task_id))


@app.post(
    "/tasks/{task_id}/execute",
    tags=["Task Management"],
    response_model=ExecutionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Start task execution",
    description="Creates a new execution attempt for an existing task.",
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
            "description": "Invalid task ID.",
        },
    },
)
def start_task_execution(
    task_id: UUID,
    db: Session = Depends(get_db),
):
    task = task_service.get_task(db, task_id)

    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )

    return workflow_service.start_workflow(db, str(task_id))
