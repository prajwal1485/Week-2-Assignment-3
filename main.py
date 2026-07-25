from fastapi import FastAPI, HTTPException
from typing import List

app = FastAPI()

# In-memory "database" — just a Python list.
tasks: List[dict] = [
    {"id": 1, "title": "Buy milk", "done": False},
    {"id": 2, "title": "Walk the dog", "done": True},
    {"id": 3, "title": "Finish W2 assignment", "done": False},
]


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
