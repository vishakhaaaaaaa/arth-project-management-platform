from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import or_
from ..database import get_db
from ..models import User, Project, Task
from ..schemas import TaskIn, TaskUpdate, TaskOut
from ..security import get_current_user
from ..policies import authorize

router = APIRouter(tags=["Tasks"])

def get_project_or_404(project_id: int, db: Session):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project: raise HTTPException(status_code=404, detail="Project not found")
    return project

@router.post("/api/projects/{project_id}/tasks", response_model=TaskOut, status_code=status.HTTP_201_CREATED)
def create_task(project_id: int, data: TaskIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    project = get_project_or_404(project_id, db)
    authorize(user, "create_task", project)
    if data.assignee_id and all(m.id != data.assignee_id for m in project.members):
        raise HTTPException(status_code=400, detail="Assignee must be a project member")
    task = Task(**data.model_dump(), project_id=project.id, creator_id=user.id)
    db.add(task); db.commit(); db.refresh(task)
    return task

@router.get("/api/projects/{project_id}/tasks", response_model=list[TaskOut])
def list_tasks(project_id: int, status_filter: str | None = Query(default=None, alias="status"),
               priority: str | None = None, search: str | None = None,
               page: int = Query(default=1, ge=1), page_size: int = Query(default=10, ge=1, le=100),
               db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    project = get_project_or_404(project_id, db)
    authorize(user, "view", project)
    q = db.query(Task).filter(Task.project_id == project_id)
    if status_filter: q = q.filter(Task.status == status_filter)
    if priority: q = q.filter(Task.priority == priority)
    if search: q = q.filter(or_(Task.title.ilike(f"%{search}%"), Task.description.ilike(f"%{search}%")))
    return q.order_by(Task.created_at.desc()).offset((page-1)*page_size).limit(page_size).all()

@router.get("/api/tasks/{task_id}", response_model=TaskOut)
def get_task(task_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task: raise HTTPException(status_code=404, detail="Task not found")
    authorize(user, "view", task)
    return task

@router.patch("/api/tasks/{task_id}", response_model=TaskOut)
def update_task(task_id: int, data: TaskUpdate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task: raise HTTPException(status_code=404, detail="Task not found")
    authorize(user, "update", task)
    changes = data.model_dump(exclude_unset=True)
    if "assignee_id" in changes and changes["assignee_id"] is not None:
        if all(m.id != changes["assignee_id"] for m in task.project.members):
            raise HTTPException(status_code=400, detail="Assignee must be a project member")
    if changes.get("status") == "Done":
        authorize(user, "complete", task)
    for key, value in changes.items(): setattr(task, key, value)
    db.commit(); db.refresh(task)
    return task

@router.delete("/api/tasks/{task_id}", status_code=204)
def delete_task(task_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task: raise HTTPException(status_code=404, detail="Task not found")
    authorize(user, "delete", task)
    db.delete(task); db.commit()
