import pytest
from fastapi import HTTPException
from app.models import Project, User
from app.policies import authorize

def make_user(uid):
    return User(id=uid, name=f"User {uid}", email=f"user{uid}@example.com", password_hash="test-hash")

def make_project(owner_id, member_ids):
    project = Project(id=100, name="Policy test", description="", owner_id=owner_id)
    project.members = [make_user(uid) for uid in member_ids]
    return project

def test_project_member_can_view():
    assert authorize(make_user(2), "view", make_project(1, [1, 2]))

def test_non_member_cannot_view():
    with pytest.raises(HTTPException) as exc:
        authorize(make_user(3), "view", make_project(1, [1, 2]))
    assert exc.value.status_code == 403

def test_only_owner_can_update_project():
    assert authorize(make_user(1), "update", make_project(1, [1, 2]))
    with pytest.raises(HTTPException):
        authorize(make_user(2), "update", make_project(1, [1, 2]))
