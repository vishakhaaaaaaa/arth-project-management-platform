from types import SimpleNamespace
import pytest
from fastapi import HTTPException
from app.policies import authorize

def user(uid): return SimpleNamespace(id=uid)
def project(owner, members):
    return SimpleNamespace(owner_id=owner, members=[user(i) for i in members])

def test_project_member_can_view():
    assert authorize(user(2), "view", project(1, [1,2]))

def test_non_member_cannot_view():
    with pytest.raises(HTTPException) as exc:
        authorize(user(3), "view", project(1, [1,2]))
    assert exc.value.status_code == 403

def test_only_owner_can_update_project():
    assert authorize(user(1), "update", project(1, [1,2]))
    with pytest.raises(HTTPException):
        authorize(user(2), "update", project(1, [1,2]))
