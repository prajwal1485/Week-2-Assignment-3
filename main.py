"""
Task API — a small in-memory CRUD API for a to-do list.
FlyRank Internship · Backend Track · W2 · A1

Run with:  uvicorn main:app --reload --port 8000
Docs at:   http://localhost:8000/docs
"""

from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel
from typing import Optional, List

app = FastAPI(
    title="Task API",
    version="1.0",
    description="A tiny in-memory to-do list API built for the FlyRank Backend Internship, Week 2.",
)

# ---------------------------------------------------------------------------
# In-memory "database" — just a Python list. Resets every time the server
# restarts. That's the point this week: databases (next week) fix that.
# ---------------------------------------------------------------------------

SEED_TASKS = [
    {"id": 1, "title": "Buy milk", "done": False},
    {"id": 2, "title": "Walk the dog", "done": True},
    {"id": 3, "title": "Finish W2 assignment", "done": False},
]

tasks: List[dict] = [t.copy() for t in SEED_TASKS]
next_id: int = len(SEED_TASKS) + 1


# ---------------------------------------------------------------------------
# Request/response models
# ---------------------------------------------------------------------------

class TaskCreate(BaseModel):
    title: Optional[str] = None


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    done: Optional[bool] = None


# ---------------------------------------------------------------------------
# Stage 1 — root & health
# ---------------------------------------------------------------------------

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


# ---------------------------------------------------------------------------
# Stage 2 — Read
# ---------------------------------------------------------------------------

@app.get("/tasks", summary="List tasks (optionally filter/search)")
def list_tasks(done: Optional[bool] = None, search: Optional[str] = None):
    """
    Returns all tasks. Optional query params (extras):
    - done=true/false -> only tasks matching that status
    - search=word -> only tasks whose title contains the word (case-insensitive)
    """
    result = tasks
    if done is not None:
        result = [t for t in result if t["done"] == done]
    if search:
        needle = search.lower()
        result = [t for t in result if needle in t["title"].lower()]
    return result


@app.get("/tasks/{task_id}", summary="Get a single task")
def get_task(task_id: int):
    for t in tasks:
        if t["id"] == task_id:
            return t
    raise HTTPException(status_code=404, detail=f"Task {task_id} not found")


# ---------------------------------------------------------------------------
# Stage 3 — Create
# ---------------------------------------------------------------------------

@app.post("/tasks", status_code=201, summary="Create a task")
def create_task(payload: TaskCreate):
    global next_id
    title = payload.title.strip() if payload.title else ""
    if not title:
        raise HTTPException(status_code=400, detail="title is required and cannot be empty")

    new_task = {"id": next_id, "title": title, "done": False}
    tasks.append(new_task)
    next_id += 1
    return new_task


# ---------------------------------------------------------------------------
# Stage 4 — Update & Delete
# ---------------------------------------------------------------------------

@app.put("/tasks/{task_id}", summary="Update a task")
def update_task(task_id: int, payload: TaskUpdate):
    for t in tasks:
        if t["id"] == task_id:
            if payload.title is not None:
                title = payload.title.strip()
                if not title:
                    raise HTTPException(status_code=400, detail="title cannot be empty")
                t["title"] = title
            if payload.done is not None:
                t["done"] = payload.done
            if payload.title is None and payload.done is None:
                raise HTTPException(status_code=400, detail="provide at least title or done")
            return t
    raise HTTPException(status_code=404, detail=f"Task {task_id} not found")


@app.delete("/tasks/{task_id}", status_code=204, summary="Delete a task")
def delete_task(task_id: int):
    for i, t in enumerate(tasks):
        if t["id"] == task_id:
            tasks.pop(i)
            return Response(status_code=204)
    raise HTTPException(status_code=404, detail=f"Task {task_id} not found")


# ---------------------------------------------------------------------------
# Extras — stats & reset
# ---------------------------------------------------------------------------

@app.get("/stats", summary="Task stats (extra)")
def get_stats():
    total = len(tasks)
    done = sum(1 for t in tasks if t["done"])
    return {"total": total, "done": done, "open": total - done}


@app.post("/reset", summary="Reset to seed tasks (extra)")
def reset_tasks():
    global tasks, next_id
    tasks = [t.copy() for t in SEED_TASKS]
    next_id = len(SEED_TASKS) + 1
    return {"message": "Tasks reset to seed data", "tasks": tasks}
