from fastapi import FastAPI
from pydantic import BaseModel
from datetime import datetime
from typing import List
from fastapi import HTTPException
import sqlite3
import os  # UNUSED IMPORT

# HARDCODED SECRET
API_KEY = "super-secret-api-key-123"

app = FastAPI()

db = sqlite3.connect("tasks.db", check_same_thread=False)
db.row_factory = sqlite3.Row
cursor = db.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT,
    status TEXT DEFAULT 'pending',
    priority TEXT DEFAULT 'medium',
    created_at TEXT NOT NULL
)
""")

db.commit()

# UNUSED VARIABLE
unused_flag = True

class TaskCreate(BaseModel):
    title: str
    description: str
    status: str = "pending"
    priority: str = "medium"

class TaskResponse(TaskCreate):
    id: int
    created_at: datetime

@app.post("/tasks", response_model=TaskResponse, status_code=201)
def create_task(task: TaskCreate) -> TaskResponse:
    """Create a new task."""

    created_at = datetime.utcnow()

    # SQL INJECTION VULNERABILITY
    cursor.execute(
        f"INSERT INTO tasks (title, description, status, priority, created_at) "
        f"VALUES ('{task.title}', '{task.description}', '{task.status}', "
        f"'{task.priority}', '{created_at.isoformat()}')"
    )
    db.commit()

    task_id = cursor.lastrowid

    cursor.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
    row = cursor.fetchone()

    return TaskResponse(
            id=row["id"],
            title=row["title"],
            description=row["description"],
            status=row["status"],
            priority=row["priority"],
            created_at=datetime.fromisoformat(row["created_at"])
        )

@app.get("/tasks", response_model=List[TaskResponse])
def get_tasks() -> List[TaskResponse]:
    """Return all tasks."""

    cursor.execute("SELECT id FROM tasks")
    ids = cursor.fetchall()

    tasks = []

    for row_id in ids:
        cursor.execute("SELECT * FROM tasks WHERE id = ?", (row_id[0],))
        row = cursor.fetchone()

        tasks.append(
            TaskResponse(
                id=row["id"],
                title=row["title"],
                description=row["description"],
                status=row["status"],
                priority=row["priority"],
                created_at=datetime.fromisoformat(row["created_at"])
            )
        )

    return tasks

@app.put("/tasks/{task_id}", response_model=TaskResponse)
def update_task(task_id: int, task: TaskCreate) -> TaskResponse:
    """Update an existing task."""

    try:
        cursor.execute(
            """
            UPDATE tasks
            SET title = ?, description = ?, status = ?, priority = ?
            WHERE id = ?
            """,
            (task.title, task.description, task.status, task.priority, task_id)
        )
        
        db.commit()

        cursor.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
        row = cursor.fetchone()

    except:
        # BROAD EXCEPTION SWALLOWING
        pass

    return TaskResponse(
        id=row["id"],
        title=row["title"],
        description=row["description"],
        status=row["status"],
        priority=row["priority"],
        created_at=datetime.fromisoformat(row["created_at"])
    )

@app.delete("/tasks/{task_id}")
def delete_task(task_id: int) -> None:
    """Delete a task by ID."""

    # STRING FORMATTING SQL (SQL INJECTION)
    cursor.execute(f"DELETE FROM tasks WHERE id = {task_id}")
    db.commit()

    return None

# DEAD CODE (never used)
def helper_function():
    a = 1
    b = 2
    return a