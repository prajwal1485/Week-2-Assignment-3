# Task API

A small in-memory CRUD API for a to-do list, built with **Python + FastAPI**.
FlyRank Internship · Backend Track · Week 2 · Assignment A1.

## What this is

A backend server that lets a client create, read, update, and delete tasks
(the four CRUD operations), backed by a plain in-memory Python list — no
database yet, so all data resets when the server restarts.

## How to run it

```bash
# 1. Clone the repo
git clone https://github.com/<your-username>/<your-repo>.git
cd <your-repo>

# 2. Create a virtual environment and install dependencies
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

# 3. Run the server
uvicorn main:app --reload --port 8000
```

The API is now running at `http://localhost:8000`.
Interactive Swagger docs are at **http://localhost:8000/docs**.

## Endpoints

| CRUD operation | Method | Endpoint       | Meaning                                    | Success | Errors |
|-----------------|--------|----------------|---------------------------------------------|---------|--------|
| —               | GET    | `/`            | API info                                    | 200     | —      |
| —               | GET    | `/health`      | Health check                                | 200     | —      |
| Read            | GET    | `/tasks`       | List all tasks (supports `?done=` and `?search=`) | 200 | — |
| Read            | GET    | `/tasks/{id}`  | Get a single task                           | 200     | 404 |
| Create          | POST   | `/tasks`       | Create a task (`{"title": "..."}`)          | 201     | 400 |
| Update          | PUT    | `/tasks/{id}`  | Update a task's `title` and/or `done`       | 200     | 400, 404 |
| Delete          | DELETE | `/tasks/{id}`  | Delete a task                               | 204     | 404 |
| —               | GET    | `/stats`       | Extra: `{"total", "done", "open"}`          | 200     | — |
| —               | POST   | `/reset`       | Extra: reset back to the 3 seed tasks       | 200     | — |

## Example: `curl -i` output

```
$ curl -i -X POST http://localhost:8000/tasks -H "Content-Type: application/json" -d '{"title":"Buy milk"}'

HTTP/1.1 201 Created
content-length: 40
content-type: application/json

{"id":4,"title":"Buy milk","done":false}
```

## Swagger screenshot

> Add a screenshot of `http://localhost:8000/docs` here after running the
> server locally and trying the full CRUD cycle with "Try it out".

`![Swagger UI](docs/swagger-screenshot.png)`

## The mortality experiment

Tasks are stored in a plain Python list (`tasks`) that lives only in the
server process's memory. Create a few tasks, then stop the server
(Ctrl+C) and start it again with `uvicorn main:app --port 8000` — `GET
/tasks` will show only the original 3 seed tasks again. Everything you
added is gone, because nothing was ever written to disk; the list only
existed as long as the process was running. This is exactly why Week 3
introduces a real database — to make data outlive the process.

## Validation rules

- `POST /tasks` and `PUT /tasks/{id}` reject a missing or empty (or
  whitespace-only) `title` with `400 Bad Request`.
- `PUT /tasks/{id}` also rejects a body with neither `title` nor `done`
  with `400 Bad Request`.
- Any unknown `{id}` on `GET`, `PUT`, or `DELETE` returns `404 Not Found`
  with a JSON `error`-style message.

## Tech stack

- Python 3.10+
- FastAPI (routing, validation, auto-generated OpenAPI/Swagger docs)
- Uvicorn (ASGI server)
