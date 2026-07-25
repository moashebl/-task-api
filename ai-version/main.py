"""
Task Management API — FastAPI (v2)

A beginner-friendly, in-memory Task CRUD API.
All validation errors return HTTP 400 (never 422) with {"error": "..."}.
"""

from typing import Any, Dict, List, Optional

from fastapi import FastAPI, Request, Response, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field


# ------------------------------------------------------------------------------
# Application Setup
# ------------------------------------------------------------------------------
app = FastAPI(
    title="Task Management API",
    description=(
        "A beginner-friendly Task CRUD API built with Python and FastAPI.\n\n"
        "All tasks are stored **in memory** — data is reset when the server restarts.\n\n"
        "Every error response uses the format `{\"error\": \"...\"}`."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)


# ------------------------------------------------------------------------------
# In-Memory Data Store  (seeded with 3 example tasks on startup)
# ------------------------------------------------------------------------------
tasks_db: List[Dict[str, Any]] = [
    {"id": 1, "title": "Setup FastAPI project", "done": True},
    {"id": 2, "title": "Build Task CRUD endpoints", "done": False},
    {"id": 3, "title": "Write API documentation", "done": False},
]

# Fields that PUT is allowed to accept
ALLOWED_UPDATE_FIELDS = {"title", "done"}


# ------------------------------------------------------------------------------
# Helper Functions
# ------------------------------------------------------------------------------
def get_next_task_id() -> int:
    """Return (max existing id) + 1, or 1 when the list is empty."""
    if not tasks_db:
        return 1
    return max(task["id"] for task in tasks_db) + 1


def find_task_by_id(task_id: int) -> Optional[Dict[str, Any]]:
    """Linear search for a task by its integer ID."""
    for task in tasks_db:
        if task["id"] == task_id:
            return task
    return None


def _error(status_code: int, message: str) -> JSONResponse:
    """Shortcut to build a JSON error response with the standard shape."""
    return JSONResponse(status_code=status_code, content={"error": message})


def _validate_title(value: Any) -> str:
    """
    Validate that *value* is a non-empty, non-whitespace string.

    Returns the trimmed title on success.
    Raises ValueError with a user-friendly message on failure.
    """
    # bool is a subclass of int in Python — reject it before the str check
    if isinstance(value, bool) or not isinstance(value, str):
        raise ValueError("Field 'title' must be a string")
    trimmed = value.strip()
    if not trimmed:
        raise ValueError("Field 'title' cannot be empty or contain only spaces")
    return trimmed


def _validate_done(value: Any) -> bool:
    """
    Validate that *value* is a real boolean (True / False).

    Strings like "true" or integers like 1 are rejected.
    Raises ValueError with a user-friendly message on failure.
    """
    if not isinstance(value, bool):
        raise ValueError("Field 'done' must be a boolean (true or false)")
    return value


async def _parse_json_body(request: Request) -> Dict[str, Any]:
    """
    Read and validate the raw JSON body from the request.

    Raises ValueError when the body is missing, unparseable, or not a dict.
    """
    # Read raw bytes first so we can detect truly empty bodies
    raw = await request.body()
    if not raw or not raw.strip():
        raise ValueError("Request body is required")

    try:
        body = await request.json()
    except Exception:
        raise ValueError("Invalid JSON body")

    if not isinstance(body, dict):
        raise ValueError("Request body must be a JSON object")

    return body


# ------------------------------------------------------------------------------
# Override FastAPI's default 422 handler → always return 400
# ------------------------------------------------------------------------------
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    """
    Converts Pydantic / FastAPI validation errors into HTTP 400 responses
    with the standard {"error": "..."} shape instead of the default 422.
    """
    errors = exc.errors()
    if errors:
        first = errors[0]
        loc = first.get("loc", [])
        field = loc[-1] if loc else "field"
        msg = first.get("msg", "Invalid input")
        message = f"Invalid value for '{field}': {msg}"
    else:
        message = "Invalid request payload"
    return _error(status.HTTP_400_BAD_REQUEST, message)


# ------------------------------------------------------------------------------
# Pydantic Models — used only for Swagger documentation
# ------------------------------------------------------------------------------
class TaskResponse(BaseModel):
    """Schema for a single task object."""
    id: int = Field(..., description="Unique auto-generated task identifier", examples=[1])
    title: str = Field(..., description="Task title (trimmed)", examples=["Buy groceries"])
    done: bool = Field(..., description="Whether the task is completed", examples=[False])


class TaskCreateRequest(BaseModel):
    """Schema shown in Swagger for the POST /tasks request body."""
    title: str = Field(
        ...,
        description="Title for the new task. Must be a non-empty string.",
        examples=["Buy groceries"],
    )


class TaskUpdateRequest(BaseModel):
    """Schema shown in Swagger for the PUT /tasks/{task_id} request body."""
    title: str | None = Field(
        None,
        description="New title. Must be a non-empty string if provided.",
        examples=["Buy groceries"],
    )
    done: bool | None = Field(
        None,
        description="New completion status. Must be a boolean if provided.",
        examples=[True],
    )


class ApiInfoResponse(BaseModel):
    """Schema for the root endpoint."""
    name: str = Field(..., examples=["Task Management API"])
    version: str = Field(..., examples=["1.0.0"])
    tasks_url: str = Field(..., examples=["/tasks"])


class HealthResponse(BaseModel):
    """Schema for the health endpoint."""
    status: str = Field(..., examples=["ok"])


class ErrorResponse(BaseModel):
    """Standard error envelope used by every error response."""
    error: str = Field(
        ...,
        description="Human-readable error message",
        examples=["Task 99 not found"],
    )


# ------------------------------------------------------------------------------
# Endpoints — General
# ------------------------------------------------------------------------------
@app.get(
    "/",
    response_model=ApiInfoResponse,
    status_code=status.HTTP_200_OK,
    summary="API information",
    description="Returns the API name, version, and the URL of the tasks endpoint.",
    tags=["General"],
)
async def get_api_info():
    """Return basic metadata about the API."""
    return {
        "name": "Task Management API",
        "version": "1.0.0",
        "tasks_url": "/tasks",
    }


@app.get(
    "/health",
    response_model=HealthResponse,
    status_code=status.HTTP_200_OK,
    summary="Health check",
    description="Returns `{\"status\": \"ok\"}` when the API is running.",
    tags=["General"],
)
async def health_check():
    """Return operational health status."""
    return {"status": "ok"}


# ------------------------------------------------------------------------------
# Endpoints — Tasks
# ------------------------------------------------------------------------------
@app.get(
    "/tasks",
    response_model=List[TaskResponse],
    status_code=status.HTTP_200_OK,
    summary="List all tasks",
    description="Returns every task currently stored in memory.",
    tags=["Tasks"],
)
async def get_all_tasks():
    """Return the full task list."""
    return tasks_db


@app.get(
    "/tasks/{task_id}",
    response_model=TaskResponse,
    responses={
        404: {"model": ErrorResponse, "description": "Task not found"},
    },
    status_code=status.HTTP_200_OK,
    summary="Get one task",
    description="Returns a single task by its integer ID, or 404 if it does not exist.",
    tags=["Tasks"],
)
async def get_task_by_id(task_id: int):
    """Look up a task by ID."""
    task = find_task_by_id(task_id)
    if task is None:
        return _error(status.HTTP_404_NOT_FOUND, f"Task {task_id} not found")
    return task


@app.post(
    "/tasks",
    response_model=TaskResponse,
    responses={
        400: {"model": ErrorResponse, "description": "Validation error (missing/invalid title, bad JSON, etc.)"},
    },
    status_code=status.HTTP_201_CREATED,
    summary="Create a task",
    description=(
        "Creates a new task. The `id` is auto-generated and `done` is always set "
        "to `false`, regardless of what the client sends."
    ),
    tags=["Tasks"],
)
async def create_task(request: Request):
    """Create a new task from a JSON body containing at least a `title`."""
    # ---- Parse body ----
    try:
        body = await _parse_json_body(request)
    except ValueError as exc:
        return _error(status.HTTP_400_BAD_REQUEST, str(exc))

    # ---- Title is required ----
    if "title" not in body:
        return _error(status.HTTP_400_BAD_REQUEST, "Field 'title' is required")

    # ---- Validate title ----
    try:
        clean_title = _validate_title(body["title"])
    except ValueError as exc:
        return _error(status.HTTP_400_BAD_REQUEST, str(exc))

    # ---- Build and store the task (done is ALWAYS False) ----
    new_task: Dict[str, Any] = {
        "id": get_next_task_id(),
        "title": clean_title,
        "done": False,
    }
    tasks_db.append(new_task)

    return JSONResponse(
        status_code=status.HTTP_201_CREATED,
        content=new_task,
    )


@app.put(
    "/tasks/{task_id}",
    response_model=TaskResponse,
    responses={
        400: {"model": ErrorResponse, "description": "Validation error (empty body, unknown fields, invalid values)"},
        404: {"model": ErrorResponse, "description": "Task not found"},
    },
    status_code=status.HTTP_200_OK,
    summary="Update a task",
    description=(
        "Update the `title`, `done` status, or both for an existing task. "
        "The request body must contain at least one of those two fields and "
        "no unrecognised fields."
    ),
    tags=["Tasks"],
)
async def update_task(task_id: int, request: Request):
    """Partially update a task by ID."""
    # ---- Check existence first ----
    task = find_task_by_id(task_id)
    if task is None:
        return _error(status.HTTP_404_NOT_FOUND, f"Task {task_id} not found")

    # ---- Parse body ----
    try:
        body = await _parse_json_body(request)
    except ValueError as exc:
        return _error(status.HTTP_400_BAD_REQUEST, str(exc))

    # ---- Reject empty object ----
    if not body:
        return _error(
            status.HTTP_400_BAD_REQUEST,
            "Request body must contain at least one field ('title' or 'done')",
        )

    # ---- Reject unrecognised / unrelated fields ----
    unknown = set(body.keys()) - ALLOWED_UPDATE_FIELDS
    if unknown:
        return _error(
            status.HTTP_400_BAD_REQUEST,
            f"Unknown field(s): {', '.join(sorted(unknown))}. "
            "Only 'title' and 'done' are allowed.",
        )

    # ---- Must have at least one known field ----
    has_title = "title" in body
    has_done = "done" in body

    if not has_title and not has_done:
        return _error(
            status.HTTP_400_BAD_REQUEST,
            "At least one field ('title' or 'done') must be provided",
        )

    # ---- Validate & apply title ----
    if has_title:
        try:
            task["title"] = _validate_title(body["title"])
        except ValueError as exc:
            return _error(status.HTTP_400_BAD_REQUEST, str(exc))

    # ---- Validate & apply done ----
    if has_done:
        try:
            task["done"] = _validate_done(body["done"])
        except ValueError as exc:
            return _error(status.HTTP_400_BAD_REQUEST, str(exc))

    return JSONResponse(status_code=status.HTTP_200_OK, content=task)


@app.delete(
    "/tasks/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={
        404: {"model": ErrorResponse, "description": "Task not found"},
    },
    summary="Delete a task",
    description="Removes a task by ID. Returns 204 with no body on success, or 404 if the task does not exist.",
    tags=["Tasks"],
)
async def delete_task(task_id: int):
    """Delete a task by ID."""
    task = find_task_by_id(task_id)
    if task is None:
        return _error(status.HTTP_404_NOT_FOUND, f"Task {task_id} not found")

    tasks_db.remove(task)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
