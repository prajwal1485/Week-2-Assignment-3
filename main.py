from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional

app = FastAPI()

tasks: List[dict] = [
    {"id": 1, "title": "Buy milk", "done": False},
    {"id": 2, "title": "Walk the dog", "done": True},
    {"id": 3, "title": "Finish W2 assignment", "done": False},
]
next_id = len(tasks) + 1


class TaskCreate(BaseModel):
    title: Optional[str] = None


@app.get("/")
def read_root():
    """Describes this API and lists its main endpoints."""
    return {
        "name": "Task API",
        "version": "1.0",
        "endpoints": ["/tasks"],
    }


@app.get("/health")
def health_check():
    """Used to confirm the server is alive and responding."""
    return {"status": "ok"}


@app.get("/tasks")
def list_tasks():
    """Returns all tasks."""
    return tasks


@app.get("/tasks/{task_id}")
def get_task(task_id: int):
    """Returns one task by id, or 404 if it doesn't exist."""
    for t in tasks:
        if t["id"] == task_id:
            return t
    raise HTTPException(status_code=404, detail=f"Task {task_id} not found")


@app.post("/tasks", status_code=201)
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
