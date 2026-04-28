# Real-Time Collaborative Notes and Task Board

This is a complete Notion-lite assignment project with FastAPI backend, React frontend, JWT authentication, workspaces, RBAC, notes, task board, WebSockets, presence, note versions, comments, global search, theme toggle, and Docker setup.

## Tech Stack

Backend: FastAPI, SQLAlchemy, SQLite, JWT, WebSockets
Frontend: React, Vite, Axios
Database: SQLite by default. You can switch to PostgreSQL by changing DATABASE_URL.

## Project Structure

```text
backend/
  app/
    api/              API routes
    core/             security and JWT helpers
    db/               database session
    models/           SQLAlchemy models
    schemas/          Pydantic schemas
    websocket/        WebSocket connection manager
    main.py           FastAPI app entry
frontend/
  src/
    api/              Axios client
    main.jsx          React application
    style.css         UI styles
```

## Features Covered

Authentication and User Management

- User registration
- User login
- JWT authentication
- User profile endpoint
- Password hashing
- Validation and error handling

Workspace System

- Create and list workspaces
- Owner, editor, viewer roles
- Mock email invitation through generated invite token
- Accept invitation endpoint
- API-level permission enforcement

Notes

- Create notes
- Edit notes
- Delete notes
- Markdown/simple text content
- Last five previous versions are stored
- View previous versions

Task Board

- To Do, In Progress, Done columns
- Create tasks
- Update task status
- Delete task API
- Frontend board with move buttons for status changes
- Real-time task refresh for connected users

Real-Time Collaboration

- Workspace WebSocket room
- Note changes broadcast instantly
- Task changes broadcast instantly
- Active users presence list
- Handles disconnects and stale sockets
- Unauthorized WebSocket connections are rejected

Bonus Features

- Comments API
- Global search across notes and tasks
- Real-time update notifications through WebSocket events
- Dark/light theme toggle
- Dockerized setup

## Run Backend Locally

```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Backend runs at:

```text
http://127.0.0.1:8000
```

Swagger API documentation:

```text
http://127.0.0.1:8000/docs
```

## Run Frontend Locally

Open a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at:

```text
http://127.0.0.1:5173
```

## Run With Docker

```bash
docker compose up --build
```

Frontend:

```text
http://localhost:5173
```

Backend:

```text
http://localhost:8000
```

## API Documentation Summary

Auth

```text
POST /api/auth/register
POST /api/auth/login
GET  /api/auth/me
```

Workspaces

```text
POST /api/workspaces
GET  /api/workspaces
POST /api/workspaces/{workspace_id}/invite
POST /api/workspaces/invitations/{token}/accept
GET  /api/workspaces/{workspace_id}/members
```

Notes

```text
POST   /api/workspaces/{workspace_id}/notes
GET    /api/workspaces/{workspace_id}/notes
GET    /api/workspaces/{workspace_id}/notes/{note_id}
PUT    /api/workspaces/{workspace_id}/notes/{note_id}
DELETE /api/workspaces/{workspace_id}/notes/{note_id}
GET    /api/workspaces/{workspace_id}/notes/{note_id}/versions
```

Tasks

```text
POST   /api/workspaces/{workspace_id}/tasks
GET    /api/workspaces/{workspace_id}/tasks
PUT    /api/workspaces/{workspace_id}/tasks/{task_id}
DELETE /api/workspaces/{workspace_id}/tasks/{task_id}
```

Bonus

```text
GET  /api/workspaces/{workspace_id}/search?q=keyword
POST /api/comments
```

## WebSocket Flow

Connect using:

```text
ws://localhost:8000/ws/workspaces/{workspace_id}?token=YOUR_JWT_TOKEN
```

When a user connects, the backend validates the JWT and checks workspace membership.

Presence event:

```json
{
  "type": "presence",
  "users": [
    { "id": 1, "name": "User", "email": "user@example.com" }
  ]
}
```

Note events:

```json
{ "type": "note_created", "note": {} }
{ "type": "note_updated", "note": {}, "by": "User" }
{ "type": "note_deleted", "id": 1 }
```

Task event:

```json
{ "type": "task_changed" }
```

Frontend reloads notes or tasks when these events are received.

## Database Schema Overview

users

- id
- name
- email
- hashed_password
- created_at

workspaces

- id
- name
- owner_id
- created_at

workspace_members

- id
- workspace_id
- user_id
- role
- created_at

invitations

- id
- workspace_id
- email
- role
- status
- token
- created_at

notes

- id
- workspace_id
- title
- content
- updated_by
- created_at
- updated_at

note_versions

- id
- note_id
- title
- content
- changed_by
- created_at

tasks

- id
- workspace_id
- title
- description
- status
- position
- created_by
- created_at
- updated_at

comments

- id
- target_type
- target_id
- user_id
- body
- created_at

## Assumptions and Design Decisions

- SQLite is used for easy assignment testing. PostgreSQL can be used by changing DATABASE_URL.
- Mock email invitation returns an invite token instead of sending a real email.
- Viewers can only read workspace data.
- Owners and editors can create and update notes and tasks.
- Only owners can invite users.
- Note versioning stores the last five previous versions.
- Simultaneous edits are handled with last-write-wins and version history.
- WebSocket rooms are grouped by workspace.
- Presence is maintained in memory, which is suitable for this assignment and can later be moved to Redis for multi-server scaling.

## Quick Test Flow

1. Register user one.
2. Create a workspace.
3. Create a note.
4. Open another browser or incognito window.
5. Register user two.
6. From user one, invite user two email as editor or viewer.
7. Copy invite token from the alert.
8. In Swagger, login as user two and call accept invitation endpoint.
9. Open the workspace in both browsers.
10. Edit notes and move tasks to see live updates and active users.
