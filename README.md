# ARTH — Project Management Platform

A lightweight Jira/Trello-style project and task management application.

## Planned stack
- Backend: FastAPI + SQLAlchemy
- Database: PostgreSQL (SQLite for local tests)
- Authentication: JWT access tokens and password hashing
- Authorization: centralized Policy-Based Access Control (PBAC), not role-based access control
- Frontend: React
- Containerization: Docker and Docker Compose

## Core requirements
- User registration and login
- Project CRUD and project membership
- Task CRUD, search, filtering, and pagination
- Centralized `authorize(user, action, resource)` policy checks
- Dashboard statistics and responsive UI

## Run
The complete application setup instructions will be added as implementation files are committed. Do not consider this repository submission-ready until the backend, frontend, tests, and Docker setup are implemented and verified.
