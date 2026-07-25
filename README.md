# Task API

A simple CRUD API for managing to-do tasks, built with Python and FastAPI.

The API stores tasks in memory and supports creating, reading, updating, and deleting tasks.

## Features

- Create a new task
- List all tasks
- Get a task by ID
- Update a task
- Delete a task
- Input validation
- Correct HTTP status codes
- Interactive Swagger UI documentation

## Technologies

- Python 3.10+
- FastAPI
- Uvicorn
- Swagger UI

## Installation

Clone the repository and enter the project directory:

```bash
git clone https://github.com/moashebl/task-api.git
cd task-api
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install the dependencies:

```bash
python -m pip install -r requirements.txt
```

## Run the API

```bash
python -m uvicorn main:app --reload
```

The API will run at:

```text
http://127.0.0.1:8000
```

Swagger UI documentation:

```text
http://127.0.0.1:8000/docs
```

## Endpoints

| Method | Endpoint | Description | Success status |
|---|---|---|---|
| GET | `/` | Get API information | 200 |
| GET | `/health` | Check if the server is running | 200 |
| GET | `/tasks` | Get all tasks | 200 |
| GET | `/tasks/{task_id}` | Get one task by ID | 200 |
| POST | `/tasks` | Create a new task | 201 |
| PUT | `/tasks/{task_id}` | Update an existing task | 200 |
| DELETE | `/tasks/{task_id}` | Delete a task | 204 |

## Example Task

```json
{
  "id": 1,
  "title": "Learn FastAPI",
  "done": false
}
```

## Create a Task

Request:

```bash
curl.exe -i -X POST http://127.0.0.1:8000/tasks -H "Content-Type: application/json" -d "{\"title\":\"Buy milk\"}"
```

Example response:

```text
HTTP/1.1 201 Created
content-type: application/json

{"id":4,"title":"Buy milk","done":false}
```

## Validation and Errors

The API returns JSON error messages with the appropriate status code:

- `400 Bad Request` for missing or invalid request data.
- `404 Not Found` when the requested task does not exist.

Example:

```json
{
  "error": "Task 99 not found"
}
```

## Swagger UI

![Task API Swagger UI](docs/swagger-ui.png)

## In-Memory Storage

Tasks are stored in an in-memory Python list rather than a database.

Any tasks created or modified while the server is running will be lost when the server restarts. After restarting, the original example tasks will be restored.

---

## AI vs Me

### First Prompt

I asked an AI assistant to build the same Task CRUD API using Python and FastAPI.

The prompt required:

- In-memory task storage
- GET, POST, PUT, and DELETE endpoints
- Correct HTTP status codes
- JSON validation errors
- Swagger UI documentation
- No database or authentication
- All AI-generated files to remain inside `ai-version/`

The full first prompt used was:

```text
Act as a junior backend developer.

Build a complete Task CRUD API using Python and FastAPI.

Important:
- Create the AI-generated version inside a separate folder named `ai-version`.
- Do not modify, replace, or delete any existing files outside the `ai-version` folder.
- Do not use a database or save data to files. Store all tasks in an in-memory Python list.
- Add three example tasks when the server starts.

Each task must contain:
- id: integer
- title: string
- done: boolean

Required endpoints:

1. GET /
Return basic information about the API, including its name, version, and the `/tasks` endpoint.

2. GET /health
Return:
{
  "status": "ok"
}

3. GET /tasks
Return all tasks.

4. GET /tasks/{task_id}
Return one task by ID.
If the task does not exist, return status code 404 with:
{
  "error": "Task {task_id} not found"
}

5. POST /tasks
Receive a JSON body containing:
{
  "title": "Task title"
}

Generate the next available ID, set `done` to false, add the task to the list, and return the created task with status code 201.

If the title is missing, empty, only spaces, or not a string, return status code 400 with a clear JSON error message.

6. PUT /tasks/{task_id}
Allow the client to update the task title, done status, or both.

Return the updated task with status code 200.

Return 404 if the task does not exist.
Return 400 if the request body is empty or contains invalid values.
The title must be a non-empty string.
The done field must be a boolean.

7. DELETE /tasks/{task_id}
Delete the requested task and return status code 204 with an empty response body.

Return status code 404 with a JSON error if the task does not exist.

Additional requirements:
- Use the correct HTTP status codes: 200, 201, 204, 400, and 404.
- Every error must be returned as JSON using an `error` field.
- Add useful titles, summaries, descriptions, and tags so all endpoints are clearly documented in Swagger UI.
- Swagger UI must work automatically at `/docs`.
- Keep the implementation simple, readable, and beginner-friendly.
- Include type hints where useful.
- Do not add authentication, a database, Docker, or features that were not requested.

Inside the `ai-version` folder, create:
- `main.py`
- `requirements.txt`
- `README.md`

The README must explain:
- What the project does
- How to create and activate a virtual environment
- How to install dependencies
- How to run the server with one command
- The URL for Swagger UI
- A table containing all endpoints and status codes

After generating the project:
1. Show the final folder structure.
2. Provide the complete contents of every generated file.
3. Explain any important implementation decisions.
4. Provide curl commands to test create, read, update, delete, validation errors, and unknown task IDs.
```

### What the AI Did Better

The AI version organized some repeated logic into reusable helper functions.

For example, it introduced functions for:

- Parsing JSON request bodies
- Validating task titles
- Validating the `done` field
- Creating consistent JSON error responses

This made the AI version more modular and reduced repeated code.

### What My Version Did Better

My hand-built version was simpler and easier for me to understand because I created it stage by stage.

It also followed the assignment requirements directly without adding unnecessary abstraction.

I understood every endpoint, validation condition, and status code because I implemented and tested each stage myself.

### Concrete Differences

| Area | My hand-built version | AI version |
| :--- | :--- | :--- |
| **Validation structure** | Validation is written directly inside each endpoint | Validation is moved into reusable helper functions |
| **Error responses** | `JSONResponse` is written directly where needed | A shared `_error()` helper creates error responses |
| **Unknown PUT fields** | Only expected fields are checked | Unknown fields such as `priority` explicitly return 400 |
| **Request parsing** | FastAPI `Body` is used directly | The AI manually parses the raw request body |
| **Swagger schemas** | Uses dictionaries for request bodies | Uses dedicated Pydantic request models |
| **Complexity** | Simpler and beginner-friendly | More modular but slightly more complex |

### What My First Prompt Forgot

My first prompt did not clearly specify what should happen when `PUT` receives unrelated fields.

Because of that, the AI silently decided to ignore them.

I also did not specify how missing raw request bodies should differ from empty JSON objects.

This showed me that AI output depends heavily on how precisely the requirements are written.

### Improved Prompt — Rematch

After testing the first version, I improved the prompt with stricter requirements:

```text
Review and regenerate the FastAPI Task API you created earlier.

The first version must be improved according to these strict requirements:

- Missing request bodies, empty JSON objects, missing titles, empty titles, whitespace-only titles, and invalid field types must return HTTP 400, not FastAPI's default 422 response.
- All errors must have exactly this JSON structure:
  {
    "error": "Clear error message"
  }
- POST must always set `done` to false even if the client sends another value.
- New task IDs must be generated using the highest existing ID plus one.
- PUT must accept title only, done only, or both.
- PUT with an empty object or unrelated fields must return 400.
- The title must be trimmed before it is stored.
- The done value must be a real boolean and must not accept strings such as "true".
- DELETE success must return exactly HTTP 204 with no response body.
- Unknown task IDs must return 404 for GET, PUT, and DELETE.
- Do not use a database, files, authentication, or additional external services.
- Swagger UI at `/docs` must describe all success and error responses.
- Keep all generated files inside the existing `ai-version` folder and do not modify the hand-built project outside it.

Provide the regenerated files in full and explain what changed compared with the previous version.
```

### What Changed in Version 2

The second AI version improved the following areas:

1. Unknown `PUT` fields now return HTTP 400.
2. Empty or missing request bodies return a clear JSON error.
3. `POST` explicitly ignores a client-provided `done` value and forces `false`.
4. Repeated validation logic was moved into helper functions.
5. Error response construction was centralized using `_error()`.
6. Swagger documentation includes clearer request schemas and status-code descriptions.
7. Pydantic v2-compatible examples are used.

### Final Reflection

The AI produced a more structured implementation, but I could only evaluate it correctly because I had already built the API myself.

The first result was not automatically correct. Testing exposed behavior that my prompt had not specified.

The rematch showed that better requirements produce better AI output, but the developer still needs to run, test, and review the generated code.