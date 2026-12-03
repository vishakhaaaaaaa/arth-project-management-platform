import pytest
from fastapi import HTTPException
from app.models import Project, Task, User
from app.policies import authorize

def make_project():
    owner = User(id=1, name="Owner", email="owner@example.com", password_hash="x")
    member = User(id=2, name="Member", email="member@example.com", password_hash="x")
    outsider = User(id=3, name="Outsider", email="outsider@example.com", password_hash="x")
    project = Project(id=10, name="Demo", description="", owner_id=1)
    project.members = [owner, member]
    return owner, member, outsider, project

def make_task(project, creator=1, assignee=2, status="Todo", title="Write tests", description="Add policy tests"):
    return Task(id=20, title=title, description=description, status=status,
                priority="Medium", project_id=project.id, creator_id=creator,
                assignee_id=assignee, project=project)

def test_only_project_members_can_view_tasks():
    owner, member, outsider, project = make_project()
    task = make_task(project)
    assert authorize(member, "view", task)
    with pytest.raises(HTTPException) as exc:
        authorize(outsider, "view", task)
    assert exc.value.status_code == 403

def test_only_creator_or_assignee_can_update_task():
    owner, member, outsider, project = make_project()
    task = make_task(project, creator=1, assignee=2)
    assert authorize(owner, "update", task)
    assert authorize(member, "update", task)
    with pytest.raises(HTTPException):
        authorize(outsider, "update", task)

def test_only_assignee_can_complete_task_with_required_fields():
    owner, member, outsider, project = make_project()
    task = make_task(project)
    assert authorize(member, "complete", task)
    with pytest.raises(HTTPException):
        authorize(owner, "complete", task)
    incomplete = make_task(project, title=" ", description="")
    with pytest.raises(HTTPException):
        authorize(member, "complete", incomplete)

def test_only_owner_can_delete_todo_task():
    owner, member, outsider, project = make_project()
    task = make_task(project)
    assert authorize(owner, "delete", task)
    with pytest.raises(HTTPException):
        authorize(member, "delete", task)
    task.status = "In Progress"
    with pytest.raises(HTTPException):
        authorize(owner, "delete", task)
