# Task Management API (FastAPI) — v2

A clean, beginner-friendly Task CRUD REST API built with **Python** and **FastAPI**.  
All tasks are stored **in memory** — no database, no files, no external services.

---

## What Changed from v1

| Area | v1 Behaviour | v2 Behaviour |
|:-----|:-------------|:-------------|
| **Unrelated PUT fields** | Silently ignored | Returns **400** with the list of unknown fields |
| **POST with `done` in body** | Ignored by coincidence (no explicit guard) | Explicitly hardcoded to `false` — client value is never used |
| **Empty / missing request body** | Could fall through to JSON parse error | Detected early via raw-byte check → clear **400** |
| **Validation logic** | Inline, duplicated in POST and PUT | Extracted into `_validate_title()`, `_validate_done()`, `_parse_json_body()` |
| **Error helper** | `JSONResponse(...)` repeated everywhere | Single `_error()` shortcut reduces noise |
| **Swagger descriptions** | Minimal | Richer `description` on every route, request/response models for POST and PUT |
| **Pydantic `example` kwarg** | Uses deprecated `example=` | Uses `examples=[...]` list (Pydantic v2 style) |

---

## Features

- **In-Memory Storage** — initialised with 3 example tasks on startup.
- **Full CRUD** — `GET`, `POST`, `PUT`, `DELETE` with correct HTTP status codes.
- **Strict Validation** — all errors return **HTTP 400** (never 422) with `{"error": "..."}`.
- **Auto-generated Docs** — Swagger UI (`/docs`) and ReDoc (`/redoc`).

---

## Endpoint Summary

| Method | Endpoint | Description | Success | Possible Errors |
|:-------|:---------|:------------|:-------:|:---------------:|
| `GET` | `/` | API name, version, tasks URL | `200` | — |
| `GET` | `/health` | Health check | `200` | — |
| `GET` | `/tasks` | List all tasks | `200` | — |
| `GET` | `/tasks/{task_id}` | Get one task | `200` | `404` |
| `POST` | `/tasks` | Create a task (`done` always `false`) | `201` | `400` |
| `PUT` | `/tasks/{task_id}` | Update title, done, or both | `200` | `400`, `404` |
| `DELETE` | `/tasks/{task_id}` | Delete a task | `204` | `404` |

---

## Setup

### 1. Create & Activate a Virtual Environment

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Windows (CMD):**
```cmd
python -m venv .venv
.\.venv\Scripts\activate.bat
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the Server

```bash
uvicorn main:app --reload
```

The API starts at **http://127.0.0.1:8000**

---

## API Documentation (Swagger UI)

| Interface | URL |
|:----------|:----|
| Swagger UI | **http://127.0.0.1:8000/docs** |
| ReDoc | **http://127.0.0.1:8000/redoc** |

---

## Testing with `curl`

### Read

```bash
# API info
curl http://127.0.0.1:8000/

# Health check
curl http://127.0.0.1:8000/health

# All tasks
curl http://127.0.0.1:8000/tasks

# Single task
curl http://127.0.0.1:8000/tasks/1

# Unknown task (404)
curl http://127.0.0.1:8000/tasks/999
```

### Create

```bash
# Valid (201)
curl -X POST http://127.0.0.1:8000/tasks \
     -H "Content-Type: application/json" \
     -d '{"title": "Learn FastAPI testing"}'

# Missing title (400)
curl -X POST http://127.0.0.1:8000/tasks \
     -H "Content-Type: application/json" \
     -d '{}'

# Whitespace title (400)
curl -X POST http://127.0.0.1:8000/tasks \
     -H "Content-Type: application/json" \
     -d '{"title": "   "}'

# Non-string title (400)
curl -X POST http://127.0.0.1:8000/tasks \
     -H "Content-Type: application/json" \
     -d '{"title": 12345}'

# Client sends done — still forced to false (201)
curl -X POST http://127.0.0.1:8000/tasks \
     -H "Content-Type: application/json" \
     -d '{"title": "Forced false", "done": true}'
```

### Update

```bash
# Update both fields (200)
curl -X PUT http://127.0.0.1:8000/tasks/1 \
     -H "Content-Type: application/json" \
     -d '{"title": "Updated title", "done": true}'

# Update done only (200)
curl -X PUT http://127.0.0.1:8000/tasks/2 \
     -H "Content-Type: application/json" \
     -d '{"done": true}'

# Empty body (400)
curl -X PUT http://127.0.0.1:8000/tasks/1 \
     -H "Content-Type: application/json" \
     -d '{}'

# Unrelated field (400)
curl -X PUT http://127.0.0.1:8000/tasks/1 \
     -H "Content-Type: application/json" \
     -d '{"priority": "high"}'

# Non-boolean done (400)
curl -X PUT http://127.0.0.1:8000/tasks/1 \
     -H "Content-Type: application/json" \
     -d '{"done": "true"}'

# Unknown task (404)
curl -X PUT http://127.0.0.1:8000/tasks/999 \
     -H "Content-Type: application/json" \
     -d '{"title": "Nope"}'
```

### Delete

```bash
# Success (204, no body)
curl -X DELETE http://127.0.0.1:8000/tasks/3

# Unknown task (404)
curl -X DELETE http://127.0.0.1:8000/tasks/999
```
