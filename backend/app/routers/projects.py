from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import User, Project, Task
from ..schemas import ProjectIn, ProjectOut, MemberIn, UserOut
from ..security import get_current_user
from ..policies import authorize

router = APIRouter(prefix="/api/projects", tags=["Projects"])

@router.post("", response_model=ProjectOut, status_code=status.HTTP_201_CREATED)
def create_project(data: ProjectIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    project = Project(name=data.name.strip(), description=data.description, owner_id=user.id)
    project.members.append(user)
    db.add(project); db.commit(); db.refresh(project)
    return project

@router.get("", response_model=list[ProjectOut])
def list_projects(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.query(Project).join(Project.members).filter(User.id == user.id).order_by(Project.created_at.desc()).all()

@router.get("/dashboard")
def dashboard(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    projects = db.query(Project).join(Project.members).filter(User.id == user.id).all()
    project_ids = [p.id for p in projects]
    tasks = db.query(Task).filter(Task.project_id.in_(project_ids)).all() if project_ids else []
    return {"total_projects": len(projects), "active_projects": len(projects),
            "total_tasks": len(tasks), "completed_tasks": sum(t.status == "Done" for t in tasks),
            "pending_tasks": sum(t.status != "Done" for t in tasks)}

@router.get("/{project_id}", response_model=ProjectOut)
def get_project(project_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project: raise HTTPException(status_code=404, detail="Project not found")
    authorize(user, "view", project)
    return project

@router.patch("/{project_id}", response_model=ProjectOut)
def update_project(project_id: int, data: ProjectIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project: raise HTTPException(status_code=404, detail="Project not found")
    authorize(user, "update", project)
    project.name = data.name.strip(); project.description = data.description
    db.commit(); db.refresh(project)
    return project

@router.delete("/{project_id}", status_code=204)
def delete_project(project_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project: raise HTTPException(status_code=404, detail="Project not found")
    authorize(user, "delete", project)
    db.delete(project); db.commit()

@router.get("/{project_id}/members", response_model=list[UserOut])
def list_members(project_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project: raise HTTPException(status_code=404, detail="Project not found")
    authorize(user, "view", project)
    return project.members

@router.post("/{project_id}/members", response_model=list[UserOut])
def add_member(project_id: int, data: MemberIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project: raise HTTPException(status_code=404, detail="Project not found")
    authorize(user, "manage_members", project)
    member = db.query(User).filter(User.email == data.email.lower()).first()
    if not member: raise HTTPException(status_code=404, detail="User not found; ask them to register first")
    if all(m.id != member.id for m in project.members): project.members.append(member)
    db.commit(); db.refresh(project)
    return project.members

@router.delete("/{project_id}/members/{user_id}", status_code=204)
def remove_member(project_id: int, user_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project: raise HTTPException(status_code=404, detail="Project not found")
    authorize(user, "manage_members", project)
    member = next((m for m in project.members if m.id == user_id), None)
    if not member: raise HTTPException(status_code=404, detail="Member not found")
    if member.id == project.owner_id: raise HTTPException(status_code=400, detail="Project owner cannot be removed")
    project.members.remove(member); db.commit()
