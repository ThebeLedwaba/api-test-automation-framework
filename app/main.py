from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

app = FastAPI(
    title="Task Manager API",
    description="A simple task management API — backend for automation framework demo",
    version="1.0.0"
)

# --- In-memory store ---
tasks = {}
counter = {"id": 1}


# --- Models ---
class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = ""
    priority: Optional[str] = "medium"  # low | medium | high


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    priority: Optional[str] = None
    completed: Optional[bool] = None


class Task(BaseModel):
    id: int
    title: str
    description: str
    priority: str
    completed: bool
    created_at: str


# --- Routes ---
@app.get("/", tags=["Health"])
def health_check():
    return {"status": "ok", "message": "Task Manager API is running"}


@app.get("/tasks", response_model=List[Task], tags=["Tasks"])
def get_all_tasks():
    return list(tasks.values())


@app.get("/tasks/{task_id}", response_model=Task, tags=["Tasks"])
def get_task(task_id: int):
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    return tasks[task_id]


@app.post("/tasks", response_model=Task, status_code=201, tags=["Tasks"])
def create_task(task: TaskCreate):
    if not task.title.strip():
        raise HTTPException(status_code=422, detail="Title cannot be empty")
    if task.priority not in ["low", "medium", "high"]:
        raise HTTPException(status_code=422, detail="Priority must be low, medium, or high")

    task_id = counter["id"]
    new_task = Task(
        id=task_id,
        title=task.title.strip(),
        description=task.description or "",
        priority=task.priority,
        completed=False,
        created_at=datetime.utcnow().isoformat()
    )
    tasks[task_id] = new_task
    counter["id"] += 1
    return new_task


@app.put("/tasks/{task_id}", response_model=Task, tags=["Tasks"])
def update_task(task_id: int, update: TaskUpdate):
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")

    task = tasks[task_id].dict()
    if update.title is not None:
        task["title"] = update.title.strip()
    if update.description is not None:
        task["description"] = update.description
    if update.priority is not None:
        if update.priority not in ["low", "medium", "high"]:
            raise HTTPException(status_code=422, detail="Priority must be low, medium, or high")
        task["priority"] = update.priority
    if update.completed is not None:
        task["completed"] = update.completed

    tasks[task_id] = Task(**task)
    return tasks[task_id]


@app.delete("/tasks/{task_id}", tags=["Tasks"])
def delete_task(task_id: int):
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    del tasks[task_id]
    return {"message": f"Task {task_id} deleted successfully"}


@app.delete("/tasks", tags=["Tasks"])
def clear_all_tasks():
    tasks.clear()
    counter["id"] = 1
    return {"message": "All tasks cleared"}
