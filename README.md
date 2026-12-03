# ARTH — Project Management Platform

ARTH is a lightweight project and task management workspace built with **FastAPI, React, PostgreSQL and Docker Compose**. It focuses on secure collaboration and centralized Policy-Based Access Control (PBAC).

## Features

- JWT-based registration, login, current-user endpoint and logout response.
- Password hashing; credentials are never stored as plain text.
- Project creation, listing, details, update and deletion.
- Project owner can add/remove registered members.
- Task creation, update and deletion with due dates, priorities and statuses.
- Task search, status/priority filters and pagination.
- Dashboard counts for projects and tasks.
- Responsive React interface with loading, empty and error states.
- Centralized authorization in `backend/app/policies.py`.
- OpenAPI/Swagger documentation at `/docs`.

## Technology

| Layer | Choice |
|---|---|
| Frontend | React 18, Vite, Lucide |
| Backend | Python 3.12, FastAPI |
| ORM / database | SQLAlchemy 2, PostgreSQL 16 |
| Authentication | JWT (python-jose), bcrypt password hashing |
| Authorization | Policy-Based Access Control (PBAC) |
| Runtime | Docker, Docker Compose |
| Tests | pytest |

## Run with Docker

1. Install Docker Desktop / Docker Engine with Compose.
2. Copy `.env.example` to `.env`.
3. Change `POSTGRES_PASSWORD` and `SECRET_KEY` in `.env` before sharing or deploying.
4. From the repository root run:

```bash
docker compose up --build
```

Open:
- Frontend: http://localhost:3000
- API: http://localhost:8000
- Swagger UI: http://localhost:8000/docs
- Health check: http://localhost:8000/health

Stop services with `docker compose down`. Add `-v` only if you intentionally want to delete the local PostgreSQL data volume.

## Run locally without Docker (Codespaces or development)

Use Python 3.12 and Node.js 20. From the repository root, create the virtual environment and install backend dependencies:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r backend/requirements.txt
```

Start the API in terminal 1:

```bash
cd backend
../.venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Start the frontend in terminal 2:

```bash
cd frontend
npm install
npm run dev -- --host 0.0.0.0
```

Open the forwarded Vite port **5173**. The Vite development proxy forwards `/api`, `/health`, `/docs` and `/openapi.json` to the API on port 8000. The default local database is SQLite at `backend/arth.db`; Docker Compose supplies PostgreSQL.

## Run tests

From the `backend` directory:

```bash
pytest -q
```

## API overview

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/auth/register` | Create account |
| POST | `/api/auth/login` | Obtain JWT |
| POST | `/api/auth/logout` | Logout response; client discards token |
| GET | `/api/auth/me` | Current user |
| GET/POST | `/api/projects` | List/create projects |
| GET/PATCH/DELETE | `/api/projects/{id}` | Read/update/delete project |
| GET/POST | `/api/projects/{id}/members` | List/add members |
| DELETE | `/api/projects/{id}/members/{user_id}` | Remove member |
| GET/POST | `/api/projects/{id}/tasks` | List/create tasks |
| GET/PATCH/DELETE | `/api/tasks/{id}` | Read/update/delete task |
| GET | `/api/projects/dashboard` | Dashboard statistics |

Task listing accepts `status`, `priority`, `search`, `page` and `page_size`.

## PBAC policy model

All resource authorization decisions are routed through `authorize(user, action, resource)`. Permissions are evaluated from user/resource attributes and relationships; the application does not assign roles.

| Resource/action | Policy |
|---|---|
| View project | Project member or owner |
| Update/delete project | Project owner only |
| Manage project members | Project owner only |
| Create task | Project member or owner |
| View task | Project member |
| Update task | Task creator or assignee, if a project member |
| Delete task | Project owner, and task must still be Todo |
| Complete task | Assigned project member, with non-empty title and description |

## Design notes and current limitations

- Access tokens are stateless and expire; logout tells the client to discard its token. A server-side token denylist/refresh-token flow is not included.
- Database tables are created on application startup for this compact assignment build; a migration system such as Alembic would be preferable for production.
- The API currently uses permissive CORS for local evaluation; restrict allowed origins before production deployment.
- The dashboard's active-project count currently reflects accessible projects; project lifecycle states are not modeled.
- Add a registered user's email to a project from the project membership API. A user must register before being added.
- Change all development secrets and database credentials before public deployment.

## Repository structure

```text
backend/
  app/
    routers/       # Authentication, projects, tasks
    database.py    # SQLAlchemy engine and sessions
    models.py      # User, Project, Task and membership
    schemas.py     # Pydantic validation
    security.py    # Password hashing and JWT
    policies.py    # Centralized PBAC decisions
  tests/
frontend/
  src/             # React workspace and responsive styles
  Dockerfile
docker-compose.yml
.env.example
```

## Assumptions

- The creator of a project is its owner and is automatically its first member.
- Only registered users can be added as project members.
- A task assignee must be a member of that task's project.
- Task completion requires the assignee and non-empty title/description.
- Deleting a project cascades to its tasks and membership records.
