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
    description="""
    DevFlow AI is a Multi-Agent Autonomous Software Development
    and Code Review Platform.

    It helps automate software development workflows using AI agents.

    Current capabilities:
    - Task creation and management
    - Task status tracking
    - API key authentication
    - Centralized error handling
    """,
    version="0.1.0",
    openapi_tags=[
        {
            "name": "General",
            "description": "Application information and health checks.",
        },
        {
            "name": "Task Management",
            "description": "Create, retrieve, update, and delete development tasks.",
        },
    ],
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
    description="""
    Creates a new development task for the AI agent workflow.

    Every new task is assigned a unique ID and starts with pending status.

    Requires a valid API key in the X-API-Key header.
    """,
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
    tags=["Task Management"],
    summary="Get all development tasks",
    description="""
    Returns a list of development tasks.

    Supports pagination using skip and limit query parameters.

    Requires a valid API key in the X-API-Key header.
    """,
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
    skip: int = Query(
        default=0,
        ge=0,
        description="Number of tasks to skip.",
        examples=[0],
    ),
    limit: int = Query(
        default=10,
        ge=1,
        le=100,
        description="Maximum number of tasks to return.",
        examples=[10],
    ),
):
    tasks = list(task_store.values())

    return tasks[skip : skip + limit]


@app.get(
    "/tasks/{task_id}",
    tags=["Task Management"],
    summary="Get a task by ID",
    description="""
    Retrieves the details of a specific development task using its unique ID.

    Requires a valid API key in the X-API-Key header.
    """,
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
    tags=["Task Management"],
    summary="Update task status",
    description="""
    Updates the status of an existing development task.

    Allowed statuses:
    - pending
    - analyzing
    - completed
    - failed

    Requires a valid API key in the X-API-Key header.
    """,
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
    tags=["Task Management"],
    summary="Delete a development task",
    description="""
    Permanently deletes a development task using its unique ID.

    Returns HTTP 204 when the task is successfully deleted.

    Requires a valid API key in the X-API-Key header.
    """,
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
def delete_task(task_id: UUID):
    task = task_store.get(task_id)

    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )

    del task_store[task_id]

    return Response(status_code=status.HTTP_204_NO_CONTENT)
