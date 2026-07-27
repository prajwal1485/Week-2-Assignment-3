"""
Task API — a small in-memory CRUD API for a to-do list.
FlyRank Internship · Backend Track · W2 · A1

Run with:  uvicorn main:app --reload --port 8000
Docs at:   http://localhost:8000/docs
"""

from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel
from typing import List, Optional

app = FastAPI(
    title="Task API",
    version="1.0",
    description="A tiny in-memory to-do list API built for the FlyRank Backend Internship, Week 2.",
)

tasks: List[dict] = [
    {"id": 1, "title": "Buy milk", "done": False},
    {"id": 2, "title": "Walk the dog", "done": True},
    {"id": 3, "title": "Finish W2 assignment", "done": False},
]
next_id = len(tasks) + 1


class TaskCreate(BaseModel):
    title: Optional[str] = None


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    done: Optional[bool] = None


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


@app.get("/tasks", summary="List tasks")
def list_tasks():
    """Returns all tasks."""
    return tasks


@app.get("/tasks/{task_id}", summary="Get a single task")
def get_task(task_id: int):
    """Returns one task by id, or 404 if it doesn't exist."""
    for t in tasks:
        if t["id"] == task_id:
            return t
    raise HTTPException(status_code=404, detail=f"Task {task_id} not found")


@app.post("/tasks", status_code=201, summary="Create a task")
def create_task(payload: TaskCreate):
    """Creates a new task. The server never trusts the client: title is required."""
    global next_id
    title = payload.title.strip() if payload.title else ""
    if not title:
        raise HTTPException(status_code=400, detail="title is required and cannot be empty")

    new_task = {"id": next_id, "title": title, "done": False}
    tasks.append(new_task)
    next_id += 1
    return new_task


@app.put("/tasks/{task_id}", summary="Update a task")
def update_task(task_id: int, payload: TaskUpdate):
    """Replaces a task's title and/or done. 404 if unknown, 400 if the body is empty/invalid."""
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
    """Removes a task. 404 if unknown."""
    for i, t in enumerate(tasks):
        if t["id"] == task_id:
            tasks.pop(i)
            return Response(status_code=204)
    raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
