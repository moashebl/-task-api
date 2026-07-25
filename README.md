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