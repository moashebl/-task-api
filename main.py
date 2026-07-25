from fastapi import Body, FastAPI, Response
from fastapi.responses import JSONResponse

app = FastAPI(
    title="Task API",
    description="A simple CRUD API for managing to-do tasks.",
    version="1.0",
)


tasks = [
    {
        "id": 1,
        "title": "Learn FastAPI",
        "done": False,
    },
    {
        "id": 2,
        "title": "Complete FlyRank assignment",
        "done": False,
    },
    {
        "id": 3,
        "title": "Push the project to GitHub",
        "done": False,
    },
]


@app.get(
    "/",
    summary="API information",
    description="Returns the API name, version, and available endpoints.",
    tags=["General"],
)
def read_root():
    return {
        "name": "Task API",
        "version": "1.0",
        "endpoints": ["/tasks"],
    }


@app.get(
    "/health",
    summary="Health check",
    description="Checks whether the API server is running.",
    tags=["General"],
)
def health_check():
    return {"status": "ok"}


@app.get(
    "/tasks",
    summary="List all tasks",
    description="Returns all tasks stored in memory.",
    tags=["Tasks"],
)
def get_tasks():
    return tasks


@app.get(
    "/tasks/{task_id}",
    summary="Get one task",
    description="Returns a task by its ID, or 404 if it does not exist.",
    tags=["Tasks"],
)
def get_task(task_id: int):
    for task in tasks:
        if task["id"] == task_id:
            return task

    return JSONResponse(
        status_code=404,
        content={"error": f"Task {task_id} not found"},
    )


@app.post(
    "/tasks",
    status_code=201,
    summary="Create a task",
    description="Creates a new task with done set to false.",
    tags=["Tasks"],
)
def create_task(payload: dict | None = Body(default=None)):
    if payload is None:
        return JSONResponse(
            status_code=400,
            content={"error": "Request body is required"},
        )

    title = payload.get("title")

    if not isinstance(title, str) or not title.strip():
        return JSONResponse(
            status_code=400,
            content={"error": "Title is required and cannot be empty"},
        )

    next_id = max((task["id"] for task in tasks), default=0) + 1

    new_task = {
        "id": next_id,
        "title": title.strip(),
        "done": False,
    }

    tasks.append(new_task)

    return new_task


@app.put(
    "/tasks/{task_id}",
    summary="Update a task",
    description="Updates the title and/or completion status of a task.",
    tags=["Tasks"],
)
def update_task(
    task_id: int,
    payload: dict | None = Body(default=None),
):
    selected_task = None

    for task in tasks:
        if task["id"] == task_id:
            selected_task = task
            break

    if selected_task is None:
        return JSONResponse(
            status_code=404,
            content={"error": f"Task {task_id} not found"},
        )

    if payload is None or not payload:
        return JSONResponse(
            status_code=400,
            content={"error": "Request body cannot be empty"},
        )

    allowed_fields = {"title", "done"}

    if not any(field in payload for field in allowed_fields):
        return JSONResponse(
            status_code=400,
            content={"error": "Provide title and/or done"},
        )

    if "title" in payload:
        title = payload["title"]

        if not isinstance(title, str) or not title.strip():
            return JSONResponse(
                status_code=400,
                content={"error": "Title must be a non-empty string"},
            )

        selected_task["title"] = title.strip()

    if "done" in payload:
        done = payload["done"]

        if not isinstance(done, bool):
            return JSONResponse(
                status_code=400,
                content={"error": "Done must be true or false"},
            )

        selected_task["done"] = done

    return selected_task


@app.delete(
    "/tasks/{task_id}",
    status_code=204,
    summary="Delete a task",
    description="Deletes a task by its ID and returns no content.",
    tags=["Tasks"],
)
def delete_task(task_id: int):
    for index, task in enumerate(tasks):
        if task["id"] == task_id:
            tasks.pop(index)
            return Response(status_code=204)

    return JSONResponse(
        status_code=404,
        content={"error": f"Task {task_id} not found"},
    )