from fastapi import HTTPException
from .models import User, Project, Task

def authorize(user: User, action: str, resource):
    """Central PBAC decision point. No role-based permission shortcuts are used."""
    allowed = False
    if isinstance(resource, Project):
        is_member = any(member.id == user.id for member in resource.members)
        is_owner = resource.owner_id == user.id
        if action == "view":
            allowed = is_member or is_owner
        elif action in {"update", "delete", "manage_members"}:
            allowed = is_owner
        elif action == "create_task":
            allowed = is_member or is_owner
    elif isinstance(resource, Task):
        is_member = any(member.id == user.id for member in resource.project.members)
        is_creator_or_assignee = resource.creator_id == user.id or resource.assignee_id == user.id
        if action == "view":
            allowed = is_member
        elif action == "update":
            allowed = is_member and is_creator_or_assignee
        elif action == "delete":
            allowed = is_member and resource.status == "Todo" and resource.project.owner_id == user.id
        elif action == "complete":
            allowed = is_member and resource.assignee_id == user.id and bool(resource.title.strip()) and bool(resource.description.strip())
    if not allowed:
        raise HTTPException(status_code=403, detail="Policy denied: you are not allowed to perform this action")
    return True
