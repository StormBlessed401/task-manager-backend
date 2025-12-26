from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional, List
from uuid import UUID

from sqlalchemy.orm import Session
from database import SessionLocal, engine
from models import Task, Base

from fastapi.middleware.cors import CORSMiddleware

# =====================
# APP INIT
# =====================
app = FastAPI(title="Smart Task Manager API")

# ✅ CORS (REQUIRED for Flutter Web)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # OK for assignment
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create tables
Base.metadata.create_all(bind=engine)

# =====================
# DB DEPENDENCY
# =====================
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# =====================
# SCHEMAS
# =====================
class TaskCreateRequest(BaseModel):
    title: str
    description: Optional[str] = None

class TaskResponse(BaseModel):
    id: UUID
    title: str
    description: Optional[str]
    category: str
    priority: str
    suggested_actions: List[str]

    class Config:
        orm_mode = True  # ✅ important for SQLAlchemy → Pydantic

# =====================
# SUGGESTED ACTIONS MAP
# =====================
SUGGESTED_ACTIONS_MAP = {
    "Scheduling": [
        "Block calendar",
        "Send invite",
        "Prepare agenda",
        "Set reminder"
    ],
    "Finance": [
        "Check budget",
        "Get approval",
        "Generate invoice",
        "Update records"
    ],
    "Technical": [
        "Diagnose issue",
        "Check resources",
        "Assign technician",
        "Document fix"
    ],
    "General": []
}

# =====================
# CLASSIFICATION LOGIC
# =====================
def classify_task(text: str):
    text = text.lower()

    category = "General"
    priority = "Low"

    if any(w in text for w in ["meeting", "schedule", "call"]):
        category = "Scheduling"
    elif any(w in text for w in ["bug", "fix", "error"]):
        category = "Technical"
    elif any(w in text for w in ["budget", "payment", "invoice"]):
        category = "Finance"

    if any(w in text for w in ["urgent", "today", "asap"]):
        priority = "High"
    elif any(w in text for w in ["soon", "this week"]):
        priority = "Medium"

    suggested_actions = SUGGESTED_ACTIONS_MAP.get(category, [])

    return category, priority, suggested_actions

# =====================
# PREVIEW ENDPOINT
# =====================
@app.post("/api/tasks/preview")
def preview_task(payload: TaskCreateRequest):
    combined_text = f"{payload.title} {payload.description or ''}"
    category, priority, suggested_actions = classify_task(combined_text)

    return {
        "category": category,
        "priority": priority,
        "suggested_actions": suggested_actions
    }

# =====================
# CREATE TASK
# =====================
@app.post("/api/tasks", response_model=TaskResponse)
def create_task(
    payload: TaskCreateRequest,
    db: Session = Depends(get_db),
):
    combined_text = f"{payload.title} {payload.description or ''}"
    category, priority, suggested_actions = classify_task(combined_text)

    task = Task(
        title=payload.title,
        description=payload.description,
        category=category,
        priority=priority,
        suggested_actions=suggested_actions
    )

    db.add(task)
    db.commit()
    db.refresh(task)

    return task

# =====================
# GET TASKS
# =====================
@app.get("/api/tasks", response_model=List[TaskResponse])
def get_tasks(db: Session = Depends(get_db)):
    return db.query(Task).order_by(Task.created_at.desc()).all()

# =====================
# DELETE TASK
# =====================
@app.delete("/api/tasks/{task_id}")
def delete_task(task_id: UUID, db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id == task_id).first()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    db.delete(task)
    db.commit()

    return {"message": "Task deleted"}
