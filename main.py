"""
Task API — a small SQLite-backed CRUD API for a to-do list.
FlyRank Internship · Backend Track · W2 · A1

Run with:  uvicorn main:app --reload --port 8000
Docs at:   http://localhost:8000/docs
"""

import sqlite3
from pathlib import Path
from typing import Optional

from fastapi import FastAPI
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel

DB_PATH = Path(__file__).resolve().parent / "tasks.db"

app = FastAPI(
    title="Task API",
    version="1.0",
    description="A tiny SQLite-backed to-do list API built for the FlyRank Backend Internship, Week 2.",
)

SEED_TASKS = [
    {"id": 1, "title": "Buy milk", "done": False},
    {"id": 2, "title": "Walk the dog", "done": True},
    {"id": 3, "title": "Finish W2 assignment", "done": False},
]


class TaskCreate(BaseModel):
    title: Optional[str] = None


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    done: Optional[bool] = None


def _get_connection() -> sqlite3.Connection:
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def _initialize_database() -> None:
    with _get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                done BOOLEAN NOT NULL DEFAULT 0
            )
            """
        )
        existing_count = connection.execute("SELECT COUNT(*) AS count FROM tasks").fetchone()["count"]
        if existing_count == 0:
            connection.executemany(
                "INSERT INTO tasks (id, title, done) VALUES (?, ?, ?)",
                [(task["id"], task["title"], int(task["done"])) for task in SEED_TASKS],
            )
        connection.commit()


_initialize_database()


@app.get("/", summary="API info")
def read_root():
    """Describes this API and lists its main endpoints."""
    return {
        "name": "Task API",
        "version": "1.0",
        "endpoints": ["/tasks"],
    }


@app.get("/health", summary="Health check")
def health_check():
    """Used to confirm the server is alive and responding."""
    return {"status": "ok"}


@app.get("/tasks", summary="List tasks (optionally filter/search)")
def list_tasks(done: Optional[bool] = None, search: Optional[str] = None):
    """
    Returns all tasks. Optional query params (extras):
    - done=true/false -> only tasks matching that status
    - search=word -> only tasks whose title contains the word (case-insensitive)
    """
    query = "SELECT id, title, done FROM tasks"
    params = []
    filters = []

    if done is not None:
        filters.append("done = ?")
        params.append(1 if done else 0)
    if search:
        filters.append("lower(title) LIKE ?")
        params.append(f"%{search.lower()}%")
    if filters:
        query += " WHERE " + " AND ".join(filters)

    query += " ORDER BY id"

    with _get_connection() as connection:
        rows = connection.execute(query, params).fetchall()

    return [{"id": row["id"], "title": row["title"], "done": bool(row["done"])} for row in rows]


@app.get("/tasks/{task_id}", summary="Get a single task")
def get_task(task_id: int):
    with _get_connection() as connection:
        row = connection.execute(
            "SELECT id, title, done FROM tasks WHERE id = ?",
            (task_id,),
        ).fetchone()

    if row is None:
        return JSONResponse(status_code=404, content={"error": "Task not found"})

    return {"id": row["id"], "title": row["title"], "done": bool(row["done"])}


@app.post("/tasks", status_code=201, summary="Create a task")
def create_task(payload: TaskCreate):
    title = payload.title.strip() if payload.title else ""
    if not title:
        return JSONResponse(status_code=400, content={"error": "title is required and cannot be empty"})

    with _get_connection() as connection:
        cursor = connection.execute(
            "INSERT INTO tasks (title, done) VALUES (?, ?)",
            (title, 0),
        )
        connection.commit()
        task_id = cursor.lastrowid

    return {"id": task_id, "title": title, "done": False}


@app.put("/tasks/{task_id}", summary="Update a task")
def update_task(task_id: int, payload: TaskUpdate):
    if payload.title is not None:
        title = payload.title.strip()
        if not title:
            return JSONResponse(status_code=400, content={"error": "title cannot be empty"})
    else:
        title = None

    if payload.title is None and payload.done is None:
        return JSONResponse(status_code=400, content={"error": "provide at least title or done"})

    with _get_connection() as connection:
        existing = connection.execute("SELECT id FROM tasks WHERE id = ?", (task_id,)).fetchone()
        if existing is None:
            return JSONResponse(status_code=404, content={"error": "Task not found"})

        updates = []
        values = []
        if title is not None:
            updates.append("title = ?")
            values.append(title)
        if payload.done is not None:
            updates.append("done = ?")
            values.append(1 if payload.done else 0)
        values.append(task_id)
        connection.execute(f"UPDATE tasks SET {', '.join(updates)} WHERE id = ?", values)
        connection.commit()

        row = connection.execute(
            "SELECT id, title, done FROM tasks WHERE id = ?",
            (task_id,),
        ).fetchone()

    return {"id": row["id"], "title": row["title"], "done": bool(row["done"])}


@app.delete("/tasks/{task_id}", status_code=204, summary="Delete a task")
def delete_task(task_id: int):
    with _get_connection() as connection:
        existing = connection.execute("SELECT id FROM tasks WHERE id = ?", (task_id,)).fetchone()
        if existing is None:
            return JSONResponse(status_code=404, content={"error": "Task not found"})
        connection.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        connection.commit()

    return Response(status_code=204)


@app.get("/stats", summary="Task stats (extra)")
def get_stats():
    with _get_connection() as connection:
        total = connection.execute("SELECT COUNT(*) AS count FROM tasks").fetchone()["count"]
        done = connection.execute("SELECT COUNT(*) AS count FROM tasks WHERE done = 1").fetchone()["count"]
    return {"total": total, "done": done, "open": total - done}


@app.post("/reset", summary="Reset to seed tasks (extra)")
def reset_tasks():
    with _get_connection() as connection:
        connection.execute("DELETE FROM tasks")
        connection.executemany(
            "INSERT INTO tasks (id, title, done) VALUES (?, ?, ?)",
            [(task["id"], task["title"], int(task["done"])) for task in SEED_TASKS],
        )
        connection.commit()

    return {"message": "Tasks reset to seed data", "tasks": [t.copy() for t in SEED_TASKS]}
