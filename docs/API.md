# AXIOM-LOOM v2.0 API Documentation

## Overview

The AXIOM-LOOM v2.0 API is a RESTful API built with FastAPI. All API endpoints are available at `http://localhost:8000/api/v1` when running locally.

**Base URL**: `http://localhost:8000/api/v1`

**Interactive Documentation**: http://localhost:8000/docs (OpenAPI/Swagger)

## Authentication

Most endpoints require authentication using JWT Bearer tokens.

### Getting a Token

```bash
# Register a new user
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "username": "myuser",
    "password": "securepassword",
    "full_name": "John Doe"
  }'

# Login to get access token
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=user@example.com&password=securepassword"

# Response
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### Using the Token

Include the token in the Authorization header:

```bash
curl -X GET http://localhost:8000/api/v1/projects/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

---

## API Endpoints

### Authentication Endpoints

**Authentication Flow Diagram**

```plantuml
@startuml
actor User
participant "Web UI" as UI
participant "API Gateway" as API
database "PostgreSQL" as DB

== Registration ==
User -> UI: Enter credentials
UI -> API: POST /auth/register
API -> DB: Create user (bcrypt hash)
DB --> API: User created
API --> UI: User response + 201
UI --> User: Registration successful

== Login ==
User -> UI: Enter email/password
UI -> API: POST /auth/login
API -> DB: Verify credentials
DB --> API: User found
API -> API: Generate JWT token
API --> UI: Access token + 200
UI -> UI: Store token
UI --> User: Login successful

== Authenticated Request ==
User -> UI: Access protected resource
UI -> API: GET /projects/\n(Authorization: Bearer <token>)
API -> API: Validate JWT
API -> DB: Query data
DB --> API: Results
API --> UI: Response + 200
UI --> User: Display data

== Token Refresh ==
UI -> API: POST /auth/refresh\n(Authorization: Bearer <old_token>)
API -> API: Validate old token
API -> API: Generate new JWT
API --> UI: New access token + 200
UI -> UI: Update stored token

@enduml
```

#### POST /api/v1/auth/register
Register a new user account.

**Request Body**:
```json
{
  "email": "user@example.com",
  "username": "myuser",
  "password": "securepassword",
  "full_name": "John Doe"
}
```

**Response** (201 Created):
```json
{
  "id": "uuid",
  "email": "user@example.com",
  "username": "myuser",
  "full_name": "John Doe",
  "is_active": true,
  "created_at": "2025-01-09T10:00:00Z"
}
```

---

#### POST /api/v1/auth/login
Login with email and password to get access token.

**Request Body** (form-urlencoded):
```
username=user@example.com
password=securepassword
```

**Response** (200 OK):
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

---

#### POST /api/v1/auth/refresh
Refresh an expired access token.

**Headers**: `Authorization: Bearer <token>`

**Response** (200 OK):
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

---

#### POST /api/v1/auth/logout
Logout (invalidate current session).

**Headers**: `Authorization: Bearer <token>`

**Response** (200 OK):
```json
{
  "message": "Successfully logged out"
}
```

---

#### GET /api/v1/auth/me
Get current user information.

**Headers**: `Authorization: Bearer <token>`

**Response** (200 OK):
```json
{
  "id": "uuid",
  "email": "user@example.com",
  "username": "myuser",
  "full_name": "John Doe",
  "is_active": true,
  "created_at": "2025-01-09T10:00:00Z"
}
```

---

### Project Endpoints

**Project Management Flow Diagram**

```plantuml
@startuml
actor User
participant "Web UI" as UI
participant "API Gateway" as API
database "PostgreSQL" as DB

== Create Project ==
User -> UI: Fill project form\n(name, requirements, domain)
UI -> API: POST /projects/\n+ Auth token
API -> API: Validate JWT
API -> DB: INSERT project
DB --> API: Project created
API --> UI: Project response + 201
UI --> User: Show project created

== List Projects ==
User -> UI: View projects page
UI -> API: GET /projects/\n+ Auth token
API -> API: Validate JWT
API -> DB: SELECT projects\nWHERE owner_id = user
DB --> API: Project list
API --> UI: Projects array + 200
UI --> User: Display project cards

== View Project Details ==
User -> UI: Click on project
UI -> API: GET /projects/{id}\n+ Auth token
API -> API: Validate JWT
API -> DB: SELECT project\nWHERE id = {id}
DB --> API: Project with tier score
API --> UI: Project details + 200
UI --> User: Show details, workflow status,\nartifacts, tier badge

== Update Project ==
User -> UI: Edit project details
UI -> API: PATCH /projects/{id}\n+ Auth token + updates
API -> API: Validate JWT
API -> DB: UPDATE project\nSET name, description
DB --> API: Updated project
API --> UI: Project response + 200
UI --> User: Show updated details

== Delete Project ==
User -> UI: Click delete button
UI -> UI: Confirm deletion
UI -> API: DELETE /projects/{id}\n+ Auth token
API -> API: Validate JWT
API -> DB: DELETE project\nCASCADE artifacts
DB --> API: Deleted
API --> UI: 204 No Content
UI --> User: Remove from list

@enduml
```

#### POST /api/v1/projects/
Create a new project.

**Headers**: `Authorization: Bearer <token>`

**Request Body**:
```json
{
  "name": "Vehicle Diagnostics API",
  "description": "OBD-II diagnostic system",
  "requirements": "Build a REST API for vehicle diagnostics with OBD-II support...",
  "domain": "automotive",
  "source_type": "requirements"
}
```

**Response** (201 Created):
```json
{
  "id": "uuid",
  "name": "Vehicle Diagnostics API",
  "description": "OBD-II diagnostic system",
  "requirements": "Build a REST API...",
  "domain": "automotive",
  "source_type": "requirements",
  "tier": null,
  "tier_score": null,
  "repository_url": null,
  "owner_id": "uuid",
  "created_at": "2025-01-09T10:00:00Z",
  "updated_at": null
}
```

**Domain Values**: `automotive`, `iot`, `manufacturing`, `universal`

---

#### GET /api/v1/projects/
List all projects for the current user.

**Headers**: `Authorization: Bearer <token>`

**Response** (200 OK):
```json
[
  {
    "id": "uuid",
    "name": "Vehicle Diagnostics API",
    "description": "OBD-II diagnostic system",
    "domain": "automotive",
    "tier": "gold",
    "created_at": "2025-01-09T10:00:00Z"
  },
  {
    "id": "uuid",
    "name": "IoT Sensor Platform",
    "description": "MQTT sensor network",
    "domain": "iot",
    "tier": "silver",
    "created_at": "2025-01-09T09:00:00Z"
  }
]
```

---

#### GET /api/v1/projects/{project_id}
Get detailed information about a specific project.

**Headers**: `Authorization: Bearer <token>`

**Response** (200 OK):
```json
{
  "id": "uuid",
  "name": "Vehicle Diagnostics API",
  "description": "OBD-II diagnostic system",
  "requirements": "Build a REST API for vehicle diagnostics...",
  "domain": "automotive",
  "source_type": "requirements",
  "tier": "gold",
  "tier_score": {
    "documentation": 88,
    "code_quality": 85,
    "test_coverage": 82,
    "security": 90,
    "architecture": 86,
    "overall": 86
  },
  "repository_url": "https://github.com/user/vehicle-diagnostics-api",
  "owner_id": "uuid",
  "created_at": "2025-01-09T10:00:00Z",
  "updated_at": "2025-01-09T11:30:00Z"
}
```

---

#### PATCH /api/v1/projects/{project_id}
Update project information.

**Headers**: `Authorization: Bearer <token>`

**Request Body**:
```json
{
  "name": "Updated Project Name",
  "description": "Updated description"
}
```

**Response** (200 OK):
```json
{
  "id": "uuid",
  "name": "Updated Project Name",
  "description": "Updated description",
  ...
}
```

---

#### DELETE /api/v1/projects/{project_id}
Delete a project.

**Headers**: `Authorization: Bearer <token>`

**Response** (204 No Content)

---

### Workflow Endpoints

**Workflow Execution Flow Diagram**

```plantuml
@startuml
actor User
participant "Web UI" as UI
participant "API Gateway" as API
participant "Temporal" as Workflow
database "PostgreSQL" as DB
collections "6 AI Agents" as Agents

== Start Workflow ==
User -> UI: Click "Generate Architecture"
UI -> API: POST /workflows/start/{project_id}\n+ Auth token
API -> API: Validate JWT
API -> Workflow: Start workflow\n(project_id, requirements)
Workflow -> DB: Update status: RUNNING
DB --> Workflow: Saved
Workflow --> API: workflow_id
API --> UI: workflow_id + 202 Accepted
UI -> UI: Start polling status
UI --> User: Show "Workflow started"

== Poll Status (5s interval) ==
loop Every 5 seconds
    UI -> API: GET /workflows/{workflow_id}\n+ Auth token
    API -> API: Validate JWT
    API -> DB: SELECT workflow status
    DB --> API: Current phase, progress
    API --> UI: Status response + 200
    UI --> User: Update progress bar
end

== Workflow Execution (Temporal) ==
Workflow -> Agents: Phase 1: Project Architect
Agents --> Workflow: Architecture artifacts
Workflow -> DB: Save artifacts
Workflow -> Agents: Phase 2: Code Generator
Agents --> Workflow: Code artifacts
Workflow -> DB: Save artifacts
Workflow -> Agents: Phase 3: Infrastructure
Agents --> Workflow: IaC artifacts
Workflow -> DB: Save artifacts
Workflow -> Agents: Phase 4: Documentation
Agents --> Workflow: Docs artifacts
Workflow -> DB: Save artifacts
Workflow -> Agents: Phase 5: QA Assessment
Agents --> Workflow: Quality scores
Workflow -> DB: Update tier score
Workflow -> Agents: Phase 6: Repository
Agents --> Workflow: GitHub repo URL
Workflow -> DB: Update repo URL
Workflow -> DB: Update status: COMPLETED

== View Logs ==
User -> UI: Click "View Logs"
UI -> API: GET /workflows/{workflow_id}/logs\n+ Auth token
API -> DB: SELECT logs
DB --> API: Log entries
API --> UI: Logs + 200
UI --> User: Display execution logs

== Cancel Workflow ==
User -> UI: Click "Cancel"
UI -> API: POST /workflows/{workflow_id}/cancel\n+ Auth token
API -> Workflow: Send cancel signal
Workflow -> DB: Update status: CANCELLED
Workflow --> API: Cancelled
API --> UI: Status + 200
UI --> User: Show "Cancelled"

@enduml
```

#### POST /api/v1/workflows/start/{project_id}
Start the architecture generation workflow for a project.

**Headers**: `Authorization: Bearer <token>`

**Response** (202 Accepted):
```json
{
  "workflow_id": "uuid",
  "project_id": "uuid",
  "status": "RUNNING",
  "message": "Workflow started successfully"
}
```

---

#### GET /api/v1/workflows/{workflow_id}
Get workflow status and progress.

**Headers**: `Authorization: Bearer <token>`

**Response** (200 OK):
```json
{
  "workflow_id": "uuid",
  "project_id": "uuid",
  "status": "RUNNING",
  "current_phase": "code_generation",
  "phases": {
    "requirements_analysis": "completed",
    "architecture_design": "completed",
    "code_generation": "running",
    "infrastructure_generation": "pending",
    "documentation_generation": "pending",
    "quality_assessment": "pending",
    "repository_creation": "pending"
  },
  "started_at": "2025-01-09T10:00:00Z",
  "updated_at": "2025-01-09T10:15:00Z"
}
```

**Status Values**: `PENDING`, `RUNNING`, `COMPLETED`, `FAILED`, `CANCELLED`

---

#### GET /api/v1/workflows/{workflow_id}/logs
Get workflow execution logs.

**Headers**: `Authorization: Bearer <token>`

**Response** (200 OK):
```json
{
  "workflow_id": "uuid",
  "logs": [
    {
      "timestamp": "2025-01-09T10:00:00Z",
      "level": "INFO",
      "phase": "requirements_analysis",
      "message": "Starting requirements analysis"
    },
    {
      "timestamp": "2025-01-09T10:05:00Z",
      "level": "INFO",
      "phase": "requirements_analysis",
      "message": "Requirements analysis completed"
    }
  ]
}
```

---

#### POST /api/v1/workflows/{workflow_id}/cancel
Cancel a running workflow.

**Headers**: `Authorization: Bearer <token>`

**Response** (200 OK):
```json
{
  "workflow_id": "uuid",
  "status": "CANCELLED",
  "message": "Workflow cancelled successfully"
}
```

---

### Artifact Endpoints

**Artifact Retrieval Flow Diagram**

```plantuml
@startuml
actor User
participant "Web UI" as UI
participant "API Gateway" as API
database "PostgreSQL" as DB
participant "ZIP Generator" as ZIP

== List Artifacts ==
User -> UI: View project details
UI -> API: GET /artifacts/project/{project_id}\n+ Auth token
API -> API: Validate JWT & ownership
API -> DB: SELECT artifacts\nWHERE project_id\nGROUP BY artifact_type
DB --> API: Artifacts by type
API --> UI: Grouped artifacts + 200
UI --> User: Display artifact tree\n(collapsible by type)

== View Artifact ==
User -> UI: Click artifact "View" button
UI -> API: GET /artifacts/{artifact_id}\n+ Auth token
API -> API: Validate JWT & ownership
API -> DB: SELECT artifact\nWITH content
DB --> API: Full artifact data
API --> UI: Artifact + content + 200
UI -> UI: Open modal viewer
UI --> User: Show content in modal\n(markdown/code preview)

== Download All Artifacts ==
User -> UI: Click "Download All"
UI -> API: GET /artifacts/project/{project_id}/download\n+ Auth token
API -> API: Validate JWT & ownership
API -> DB: SELECT ALL artifacts\nWHERE project_id
DB --> API: All artifacts with content
API -> ZIP: Create in-memory ZIP
ZIP -> ZIP: Add each artifact\nwith file_path structure
ZIP --> API: ZIP binary
API --> UI: ZIP file + 200\n(application/zip)
UI -> UI: Browser download
UI --> User: Save artifacts.zip

== Delete Artifact ==
User -> UI: Click "Delete" on artifact
UI -> UI: Confirm deletion
UI -> API: DELETE /artifacts/{artifact_id}\n+ Auth token
API -> API: Validate JWT & ownership
API -> DB: DELETE artifact
DB --> API: Deleted
API --> UI: Success + 200
UI --> User: Remove from list

@enduml
```

#### GET /api/v1/artifacts/project/{project_id}
List all artifacts for a project, grouped by type.

**Headers**: `Authorization: Bearer <token>`

**Response** (200 OK):
```json
{
  "project_id": "uuid",
  "total_artifacts": 15,
  "artifacts_by_type": {
    "readme": [
      {
        "id": "uuid",
        "name": "README.md",
        "file_path": "README.md",
        "size_bytes": 5432,
        "created_by_agent": "DocumentationAgent",
        "created_at": "2025-01-09T10:30:00Z"
      }
    ],
    "api_code": [
      {
        "id": "uuid",
        "name": "main.py",
        "file_path": "app/main.py",
        "size_bytes": 2048,
        "created_by_agent": "CodeGeneratorAgent",
        "created_at": "2025-01-09T10:20:00Z"
      }
    ],
    "docker_compose": [
      {
        "id": "uuid",
        "name": "docker-compose.yml",
        "file_path": "docker-compose.yml",
        "size_bytes": 1234,
        "created_by_agent": "InfrastructureAgent",
        "created_at": "2025-01-09T10:25:00Z"
      }
    ]
  }
}
```

**Artifact Types**:
- `readme`, `api_docs`, `architecture_diagram`, `adr`, `runbook`
- `api_code`, `database_schema`, `test_code`
- `docker_compose`, `terraform`, `kubernetes`
- `quality_report`, `security_report`, `tier_assessment`

---

#### GET /api/v1/artifacts/{artifact_id}
Get a specific artifact with full content.

**Headers**: `Authorization: Bearer <token>`

**Response** (200 OK):
```json
{
  "id": "uuid",
  "name": "README.md",
  "artifact_type": "readme",
  "file_path": "README.md",
  "content": "# Vehicle Diagnostics API\n\n## Overview\n...",
  "size_bytes": 5432,
  "mime_type": "text/markdown",
  "created_by_agent": "DocumentationAgent",
  "created_at": "2025-01-09T10:30:00Z",
  "project_id": "uuid"
}
```

---

#### GET /api/v1/artifacts/project/{project_id}/download
Download all project artifacts as a ZIP file.

**Headers**: `Authorization: Bearer <token>`

**Response** (200 OK):
- Content-Type: `application/zip`
- Content-Disposition: `attachment; filename=project-name-artifacts.zip`
- Binary ZIP file containing all artifacts

**Example**:
```bash
curl -X GET http://localhost:8000/api/v1/artifacts/project/{project_id}/download \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -o artifacts.zip
```

---

#### DELETE /api/v1/artifacts/{artifact_id}
Delete a specific artifact.

**Headers**: `Authorization: Bearer <token>`

**Response** (200 OK):
```json
{
  "message": "Artifact deleted successfully"
}
```

---

### Health Check Endpoints

**Health Check Flow Diagram**

```plantuml
@startuml
participant "Monitoring System" as Monitor
participant "API Gateway" as API
database "PostgreSQL" as DB
database "Redis" as Redis

== Basic Health Check ==
Monitor -> API: GET /health
API --> Monitor: {"status": "healthy"} + 200

== Readiness Probe ==
Monitor -> API: GET /health/ready
API -> DB: Test connection
DB --> API: Connected
API -> Redis: Test connection
Redis --> API: Connected
API --> Monitor: {"status": "ready",\n"database": "connected",\n"redis": "connected"} + 200

alt Database Failure
    Monitor -> API: GET /health/ready
    API -> DB: Test connection
    DB --> API: Connection failed
    API --> Monitor: {"status": "not ready",\n"database": "disconnected"} + 503
end

== Liveness Probe ==
Monitor -> API: GET /health/live
API --> Monitor: {"status": "alive"} + 200

note right of Monitor
  **Kubernetes/Docker Health Checks**

  Readiness: Determines if pod
  should receive traffic

  Liveness: Determines if pod
  should be restarted
end note

@enduml
```

#### GET /health
Basic health check.

**Response** (200 OK):
```json
{
  "status": "healthy",
  "version": "2.0.0"
}
```

---

#### GET /health/ready
Readiness probe (checks database connectivity).

**Response** (200 OK):
```json
{
  "status": "ready",
  "database": "connected",
  "redis": "connected"
}
```

---

#### GET /health/live
Liveness probe (checks if API is running).

**Response** (200 OK):
```json
{
  "status": "alive"
}
```

---

## Error Responses

All endpoints may return the following error responses:

### 400 Bad Request
Invalid request parameters or body.

```json
{
  "detail": "Invalid input: email is required"
}
```

### 401 Unauthorized
Missing or invalid authentication token.

```json
{
  "detail": "Not authenticated"
}
```

### 403 Forbidden
User does not have permission to access the resource.

```json
{
  "detail": "You don't have access to this project"
}
```

### 404 Not Found
Requested resource does not exist.

```json
{
  "detail": "Project not found"
}
```

### 422 Unprocessable Entity
Request validation failed (Pydantic validation error).

```json
{
  "detail": [
    {
      "loc": ["body", "email"],
      "msg": "value is not a valid email address",
      "type": "value_error.email"
    }
  ]
}
```

### 500 Internal Server Error
Server-side error.

```json
{
  "detail": "Internal server error"
}
```

---

## Rate Limiting

**Current Status**: No rate limiting implemented

**Future**: Rate limiting will be added with the following limits:
- Anonymous: 10 requests/minute
- Authenticated: 100 requests/minute
- Project creation: 10 projects/hour

---

## Pagination

**Current Status**: No pagination implemented for list endpoints

**Future**: Pagination will be added with query parameters:
- `page`: Page number (default: 1)
- `page_size`: Items per page (default: 20, max: 100)

Example:
```
GET /api/v1/projects/?page=2&page_size=10
```

---

## Webhooks

**Current Status**: No webhook support

**Future**: Webhook support for workflow events:
- `workflow.started`
- `workflow.phase_completed`
- `workflow.completed`
- `workflow.failed`

---

## Summary

AXIOM-LOOM v2.0 provides **21 API endpoints** across 5 categories:

| Category | Endpoints | Description |
|----------|-----------|-------------|
| **Authentication** | 5 | User registration, login, token management |
| **Projects** | 5 | CRUD operations for projects |
| **Workflows** | 4 | Start, monitor, cancel workflows |
| **Artifacts** | 4 | View, download, delete artifacts |
| **Health** | 3 | Health checks for monitoring |

**Total**: 21 endpoints

---

## Interactive API Documentation

For interactive API exploration with the ability to test endpoints directly:

1. Start the application: `docker-compose up -d`
2. Visit: http://localhost:8000/docs (Swagger UI)
3. Or visit: http://localhost:8000/redoc (ReDoc)

Both interfaces provide:
- Full endpoint documentation
- Request/response schemas
- Interactive "Try it out" functionality
- Authentication support

---

**Last Updated**: January 2025
**API Version**: 2.0.0
