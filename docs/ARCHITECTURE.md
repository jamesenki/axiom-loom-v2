# AXIOM-LOOM v2.0 Architecture

## Table of Contents

- [System Overview](#system-overview)
- [Architecture Principles](#architecture-principles)
- [Component Architecture](#component-architecture)
- [Multi-Agent System](#multi-agent-system)
- [Workflow Orchestration](#workflow-orchestration)
- [Data Flow](#data-flow)
- [Technology Stack](#technology-stack)
- [Security Architecture](#security-architecture)
- [Deployment Architecture](#deployment-architecture)

---

## System Overview

AXIOM-LOOM v2.0 is an autonomous architecture generation platform that transforms natural language requirements into production-ready software systems. The system uses a multi-agent architecture where specialized AI agents collaborate through a workflow orchestration engine to generate complete software artifacts.

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         User Interface                           │
│                    (React + TypeScript + Vite)                   │
└──────────────────────────┬──────────────────────────────────────┘
                           │ HTTP/REST
                           ↓
┌─────────────────────────────────────────────────────────────────┐
│                         API Gateway                              │
│                    (FastAPI + Pydantic)                          │
│  ┌────────────┬────────────┬────────────┬────────────┐          │
│  │    Auth    │  Projects  │ Workflows  │ Artifacts  │          │
│  └────────────┴────────────┴────────────┴────────────┘          │
└──────────────────────────┬──────────────────────────────────────┘
                           │
         ┌─────────────────┼─────────────────┐
         ↓                 ↓                 ↓
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│  PostgreSQL  │  │    Redis     │  │   Temporal   │
│   Database   │  │    Cache     │  │   Workflow   │
└──────────────┘  └──────────────┘  └──────┬───────┘
                                           ↓
                           ┌───────────────────────────┐
                           │    Workflow Workers       │
                           │  (Temporal Activities)    │
                           └───────────┬───────────────┘
                                       ↓
                           ┌───────────────────────────┐
                           │    6 AI Agents            │
                           │  (LangChain + LLM APIs)   │
                           └───────────────────────────┘
```

---

## Architecture Principles

### 1. Autonomous Operation
- AI agents operate independently without human intervention
- Self-correcting workflows with error handling
- Automatic retry mechanisms for transient failures

### 2. Multi-Agent Collaboration
- Specialized agents with distinct responsibilities
- Sequential execution with artifact passing
- Shared context through workflow state

### 3. Reliability & Durability
- Temporal workflow engine ensures guaranteed execution
- Automatic recovery from failures
- Persistent state across restarts

### 4. Modularity & Extensibility
- Monorepo structure with clear boundaries
- New agents can be added without modifying existing code
- Plugin architecture for LLM providers

### 5. Local-First Development
- Complete system runs on localhost
- No cloud dependencies for core functionality
- Docker Compose for easy deployment

### 6. Quality-Driven
- Comprehensive testing (70%+ coverage)
- Automated security scanning
- Tier classification system (Bronze/Silver/Gold/Platinum)

---

## Component Architecture

### Frontend (apps/web)

**Technology**: React 18 + TypeScript + Vite + Tailwind CSS

```
apps/web/
├── src/
│   ├── pages/
│   │   ├── Login.tsx                 # Authentication
│   │   ├── Projects.tsx              # Project list with search/filter
│   │   ├── ProjectDetail.tsx         # Project details + workflow progress
│   │   └── ProjectCreate.tsx         # Create new project wizard
│   ├── components/
│   │   ├── WorkflowProgress.tsx      # Real-time workflow visualization
│   │   ├── ArtifactViewer.tsx        # Artifact browser with preview
│   │   └── Layout.tsx                # App layout with navigation
│   ├── store/
│   │   └── auth.ts                   # Zustand auth state
│   └── lib/
│       └── api.ts                    # Axios API client
```

**Key Features**:
- JWT-based authentication with Zustand state management
- Real-time workflow progress polling (5-second intervals)
- Artifact viewer with modal preview
- Download all artifacts as ZIP
- Tier badges with emoji indicators (💎🥇🥈🥉)
- Domain filtering (Automotive, IoT, Manufacturing, Universal)

### Backend API (apps/api)

**Technology**: FastAPI + SQLAlchemy + Alembic + PostgreSQL

```
apps/api/
├── app/
│   ├── api/routes/
│   │   ├── auth.py                   # Register, login, JWT tokens
│   │   ├── projects.py               # CRUD operations
│   │   ├── workflows.py              # Start/status endpoints
│   │   └── artifacts.py              # List, view, download artifacts
│   ├── models/
│   │   ├── user.py                   # User model
│   │   ├── project.py                # Project model
│   │   ├── artifact.py               # Artifact model
│   │   └── workflow_status.py        # Workflow execution tracking
│   ├── core/
│   │   ├── config.py                 # Settings (env vars)
│   │   ├── security.py               # JWT, password hashing
│   │   └── logging.py                # Structured logging
│   └── db/
│       ├── session.py                # Database session factory
│       └── base.py                   # SQLAlchemy Base
```

**Key Features**:
- RESTful API with OpenAPI/Swagger documentation
- JWT authentication with bcrypt password hashing
- PostgreSQL for persistent storage
- Redis for caching and session management
- Structured logging with structlog
- CORS configuration for frontend

### Workflow Engine (packages/workflow)

**Technology**: Temporal + Python SDK

```
packages/workflow/
├── workflow.py                       # Main workflow definition
├── activities.py                     # Activity implementations
├── artifact_storage.py               # Helper functions for DB storage
└── worker.py                         # Temporal worker entrypoint
```

**Workflow Phases**:
1. Requirements Analysis (Project Architect Agent)
2. Architecture Design (Project Architect Agent)
3. Code Generation (Code Generator Agent)
4. Infrastructure Generation (Infrastructure Agent)
5. Documentation Generation (Documentation Agent)
6. Quality Assessment (QA Agent)
7. Repository Creation (Repository Management Agent)

**Key Features**:
- Guaranteed execution with Temporal durability
- Automatic retries with exponential backoff
- Workflow state persistence
- Activity timeouts and error handling
- Progress tracking via database updates

---

## Multi-Agent System

### Agent Architecture

Each agent follows a consistent pattern:

```python
class BaseAgent:
    def __init__(self):
        self.llm = self._initialize_llm()
        self.prompt_template = self._load_prompt()

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        try:
            # 1. Validate input
            # 2. Invoke LLM
            # 3. Parse output
            # 4. Return structured result
        except Exception as e:
            return {"status": "error", "error": str(e)}
```

### The 6 AI Agents

#### 1. Project Architect Agent
**Responsibility**: Requirements analysis, architecture design

**Input**:
- `project_id`: UUID
- `requirements`: Natural language requirements
- `domain`: automotive | iot | manufacturing | universal

**Output**:
- C4 Context diagram (Markdown)
- C4 Container diagram (Markdown)
- C4 Component diagram (Markdown)
- Technology stack recommendations
- Architecture Decision Records (ADRs)
- Domain-specific patterns

**Domain Patterns**:
- **Automotive**: SOVD compliance, OBD-II, ISO 14229 UDS
- **IoT**: MQTT, edge computing, time-series data
- **Manufacturing**: ISA-95, OEE calculation, MES patterns
- **Universal**: Generic REST API patterns

#### 2. Code Generator Agent
**Responsibility**: Generate production-ready code

**Input**:
- `project_id`: UUID
- `architecture`: Architecture result from Agent #1

**Output**:
- Database models (SQLAlchemy)
- API endpoints (FastAPI routes)
- Request/response schemas (Pydantic)
- Unit tests (pytest)
- Integration tests

**Generated Artifacts**:
- `app/models/*.py` - Database models
- `app/api/routes/*.py` - API endpoints
- `app/schemas/*.py` - Pydantic schemas
- `tests/test_*.py` - Test files

#### 3. Infrastructure Agent
**Responsibility**: Generate infrastructure as code

**Input**:
- `project_id`: UUID
- `architecture`: Architecture result
- `code`: Code generation result

**Output**:
- `docker-compose.yml` (for local development)
- Terraform templates (validated, reference only)
- Kubernetes manifests (reference only)

**Key Features**:
- Multi-service Docker Compose configurations
- Health checks and depends_on
- Volume mounts for data persistence
- Terraform with provider configuration

#### 4. Documentation Agent
**Responsibility**: Generate comprehensive documentation

**Input**:
- `project_id`: UUID
- `architecture`: Architecture result
- `code`: Code generation result
- `infrastructure`: Infrastructure result

**Output**:
- `README.md` - Setup instructions, features, tech stack
- `API_DOCS.md` - OpenAPI documentation
- `ARCHITECTURE.md` - Architecture documentation
- `RUNBOOK.md` - Operational procedures

**Documentation Sections**:
- Overview and features
- Getting started (prerequisites, installation)
- Technology stack
- API endpoints with examples
- Deployment instructions
- Troubleshooting guide

#### 5. QA Agent
**Responsibility**: Quality assessment and tier classification

**Input**:
- `project_id`: UUID
- `architecture`: Architecture result
- `code`: Code generation result
- `documentation`: Documentation result

**Output**:
- Quality scores (0-100 for each dimension)
  - Code Quality
  - Test Coverage
  - Security
  - Documentation
  - Architecture
- Tier classification: Bronze/Silver/Gold/Platinum
- Issues identified
- Recommendations

**Tier Thresholds**:
- **Platinum**: 90+ overall score
- **Gold**: 80-89 overall score
- **Silver**: 70-79 overall score
- **Bronze**: <70 overall score

**Scoring Weights**:
- Code Quality: 25%
- Test Coverage: 20%
- Security: 25%
- Documentation: 15%
- Architecture: 15%

#### 6. Repository Management Agent
**Responsibility**: GitHub repository creation and management

**Input**:
- `project_id`: UUID
- `project_name`: Repository name
- `all_artifacts`: All generated artifacts
- `owner`: GitHub username

**Output**:
- `repository_url`: GitHub repository URL
- `local_path`: Local directory path

**Operations**:
1. Create local directory structure
2. Write all artifacts to files
3. Initialize git repository
4. Create GitHub repository via `gh` CLI
5. Add remote and push code
6. Create initial commit

---

## Workflow Orchestration

### Temporal Workflow

```python
@workflow.defn
class ArchitectureGenerationWorkflow:
    @workflow.run
    async def run(self, project_id: str, requirements: str, domain: str) -> dict:
        # Phase 1: Requirements Analysis
        arch_result = await workflow.execute_activity(
            analyze_requirements,
            args=[project_id, requirements, domain],
            start_to_close_timeout=timedelta(minutes=10)
        )

        # Phase 2: Code Generation
        code_result = await workflow.execute_activity(
            generate_code,
            args=[project_id, arch_result],
            start_to_close_timeout=timedelta(minutes=15)
        )

        # Phase 3: Infrastructure Generation
        infra_result = await workflow.execute_activity(
            generate_infrastructure,
            args=[project_id, arch_result, code_result],
            start_to_close_timeout=timedelta(minutes=10)
        )

        # Phase 4: Documentation Generation
        docs_result = await workflow.execute_activity(
            generate_documentation,
            args=[project_id, arch_result, code_result, infra_result],
            start_to_close_timeout=timedelta(minutes=10)
        )

        # Phase 5: Quality Assessment
        qa_result = await workflow.execute_activity(
            assess_quality,
            args=[project_id, arch_result, code_result, docs_result],
            start_to_close_timeout=timedelta(minutes=10)
        )

        # Phase 6: Repository Creation
        repo_result = await workflow.execute_activity(
            create_repository,
            args=[project_id, project_name, all_artifacts],
            start_to_close_timeout=timedelta(minutes=15)
        )

        return {
            "status": "completed",
            "repository_url": repo_result["repository_url"],
            "tier": qa_result["tier_assessment"]["tier"]
        }
```

### Error Handling

- **Activity Retries**: Exponential backoff (1s, 2s, 4s, 8s, 16s)
- **Timeout Handling**: Each activity has specific timeout
- **Graceful Degradation**: Agents return error status, not exceptions
- **State Persistence**: Workflow state saved after each activity

---

## Data Flow

### Project Creation Flow

```
1. User submits requirements via Web UI
   ↓
2. POST /api/v1/projects/ creates Project record
   ↓
3. POST /api/v1/workflows/start/{project_id} initiates Temporal workflow
   ↓
4. Workflow executes 6 activities sequentially:
   a. Project Architect Agent → architecture artifacts
   b. Code Generator Agent → code artifacts
   c. Infrastructure Agent → IaC artifacts
   d. Documentation Agent → documentation artifacts
   e. QA Agent → quality report + tier score
   f. Repository Agent → GitHub repository
   ↓
5. Each activity saves artifacts to PostgreSQL
   ↓
6. Workflow status updated in database after each phase
   ↓
7. Frontend polls GET /api/v1/workflows/status/{workflow_id}
   ↓
8. User views artifacts via GET /api/v1/artifacts/project/{project_id}
```

### Artifact Storage

```sql
-- Artifacts table
CREATE TABLE artifacts (
    id UUID PRIMARY KEY,
    project_id UUID REFERENCES projects(id),
    artifact_type VARCHAR(50),  -- readme, api_code, docker_compose, etc.
    name VARCHAR(255),
    file_path VARCHAR(500),
    content TEXT,
    size_bytes INTEGER,
    mime_type VARCHAR(100),
    created_by_agent VARCHAR(100),
    created_at TIMESTAMP
);
```

**Artifact Types**:
- `readme`, `api_docs`, `architecture_diagram`, `adr`, `runbook`
- `api_code`, `database_schema`, `test_code`
- `docker_compose`, `terraform`, `kubernetes`
- `quality_report`, `security_report`, `tier_assessment`

---

## Technology Stack

### Backend Stack

| Component | Technology | Purpose |
|-----------|------------|---------|
| **API Framework** | FastAPI 0.104+ | REST API with OpenAPI docs |
| **Database** | PostgreSQL 15+ | Persistent data storage |
| **Cache** | Redis 7+ | Session management, caching |
| **ORM** | SQLAlchemy 2.0+ | Database abstraction |
| **Migrations** | Alembic | Schema versioning |
| **Workflow Engine** | Temporal | Durable workflow orchestration |
| **Agent Framework** | LangChain 0.1+ | LLM agent abstraction |
| **LLM Provider** | OpenAI GPT-4 Turbo | Primary LLM |
| **LLM Provider** | Anthropic Claude 3.5 | Fallback LLM |
| **Validation** | Pydantic 2.0+ | Data validation |
| **Authentication** | JWT + passlib | Token-based auth |
| **Logging** | structlog | Structured logging |

### Frontend Stack

| Component | Technology | Purpose |
|-----------|------------|---------|
| **Framework** | React 18 | UI framework |
| **Language** | TypeScript 5+ | Type-safe JavaScript |
| **Build Tool** | Vite 5+ | Fast builds and HMR |
| **Styling** | Tailwind CSS 3+ | Utility-first CSS |
| **State Management** | Zustand | Lightweight state |
| **Data Fetching** | Axios | HTTP client |
| **Routing** | React Router 6 | Client-side routing |
| **Icons** | Lucide React | Icon library |

### Testing Stack

| Component | Technology | Purpose |
|-----------|------------|---------|
| **Test Framework** | pytest 7+ | Python testing |
| **Async Testing** | pytest-asyncio | Async test support |
| **Coverage** | pytest-cov | Code coverage |
| **Mocking** | pytest-mock | Mock objects |
| **API Testing** | TestClient (FastAPI) | API endpoint testing |
| **Frontend Testing** | Vitest | React component testing |
| **Security Scanning** | Bandit, Safety | Vulnerability detection |
| **IaC Validation** | Checkov | Infrastructure security |

---

## Security Architecture

### Authentication & Authorization

**JWT Token Flow**:
```
1. User submits credentials → POST /api/v1/auth/login
2. API validates credentials (bcrypt password verification)
3. API generates JWT with user claims (sub, exp)
4. Frontend stores token in memory (Zustand state)
5. Frontend includes token in Authorization header for all requests
6. API validates token on each request (JWT signature + expiration)
```

**Password Security**:
- Bcrypt hashing with salt rounds (12)
- Password strength validation (min 8 characters)
- No password storage in plaintext

**Token Security**:
- JWT with HS256 algorithm
- 30-minute expiration
- Secret key from environment variable
- Token revocation not implemented (stateless tokens)

### API Security

**Protection Measures**:
- CORS configuration (whitelist origins)
- Input validation with Pydantic
- SQL injection prevention (ORM parameterized queries)
- Rate limiting (future enhancement)
- HTTPS required in production (not enforced in dev)

### Data Security

**Database**:
- PostgreSQL with user authentication
- Environment variable for connection string
- Prepared statements via SQLAlchemy

**Secrets Management**:
- Environment variables for all secrets
- `.env` file in `.gitignore`
- No hardcoded credentials

### Security Scanning

**Automated Scans**:
- **Bandit**: Python code security linter
- **Safety**: Dependency vulnerability scanner
- **Checkov**: Infrastructure security scanner
- **GitHub Dependabot**: Automated dependency updates

---

## Deployment Architecture

### Local Development (Docker Compose)

```yaml
services:
  api:
    build: ./apps/api
    ports: ["8000:8000"]
    environment:
      - DATABASE_URL=postgresql://...
      - REDIS_URL=redis://...
    depends_on:
      - db
      - redis

  web:
    build: ./apps/web
    ports: ["3000:80"]

  db:
    image: postgres:15
    ports: ["5432:5432"]
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine
    ports: ["6379:6379"]

  temporal:
    image: temporalio/auto-setup:latest
    ports: ["7233:7233", "8088:8088"]

  workflow-worker:
    build: ./packages/workflow
    depends_on:
      - temporal
      - db
```

### Test Environment (docker-compose.test.yml)

Separate test infrastructure with:
- Isolated PostgreSQL instance (port 5433)
- Isolated Redis instance (port 6380)
- Test-specific environment variables
- Ephemeral data (cleaned after tests)

### CI/CD Pipeline (GitHub Actions)

**Pipeline Stages**:
1. **Code Quality**: Black, isort, Flake8, MyPy
2. **Security**: Bandit, Safety, Checkov
3. **Agent Tests**: Unit tests with LLM mocking
4. **Workflow Tests**: Integration tests with PostgreSQL/Redis
5. **API Tests**: FastAPI endpoint tests
6. **Frontend Tests**: React component tests
7. **IaC Validation**: Docker Compose and Terraform
8. **Build**: Docker image builds (main branch only)

**Triggers**:
- Push to `main` or `develop` branches
- Pull requests to `main` or `develop`

---

## Performance Considerations

### Database Optimization

- **Indexes**: Primary keys (UUID), foreign keys, commonly queried fields
- **Connection Pooling**: SQLAlchemy pool (5 min, 10 max)
- **Query Optimization**: Select only needed columns, use JOINs efficiently

### Caching Strategy

- **Redis**: Session storage, workflow status cache
- **TTL**: 1 hour for workflow status, 24 hours for artifacts
- **Cache Invalidation**: On workflow completion, artifact updates

### Scalability

**Current Limitations**:
- Single instance deployment
- No horizontal scaling
- Synchronous workflow execution

**Future Improvements**:
- Multiple workflow workers
- Load balancing (nginx)
- Read replicas for PostgreSQL
- Redis Cluster for high availability

---

## Monitoring & Observability

### Logging

**Structured Logging with structlog**:
```python
logger.info(
    "workflow_started",
    project_id=project_id,
    domain=domain,
    user_id=user_id
)
```

**Log Levels**:
- DEBUG: Detailed diagnostic information
- INFO: General informational messages
- WARNING: Warning messages
- ERROR: Error messages with stack traces

### Health Checks

**Endpoints**:
- `GET /health` - API health status
- `GET /health/db` - Database connectivity
- `GET /health/redis` - Redis connectivity

### Metrics (Future)

Planned Prometheus metrics:
- Request count and latency
- Workflow execution time
- Agent success/failure rates
- Database query performance

---

## Future Architecture Enhancements

### Short-Term (Next 3-6 Months)

1. **WebSocket Support**: Real-time workflow updates
2. **Artifact Versioning**: Track artifact changes over time
3. **Collaborative Editing**: Multiple users editing requirements
4. **Advanced Caching**: LLM response caching for similar queries

### Long-Term (6-12 Months)

1. **Cloud Deployment**: AWS/GCP deployment with Terraform
2. **Multi-Tenancy**: Isolated workspaces for organizations
3. **Plugin System**: Custom agents and workflow steps
4. **Advanced Analytics**: Usage dashboards, cost tracking
5. **API Gateway**: Kong/nginx for rate limiting, auth
6. **Observability**: Full Prometheus + Grafana stack

---

## References

- [Temporal Documentation](https://docs.temporal.io/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [LangChain Documentation](https://python.langchain.com/)
- [C4 Model](https://c4model.com/)
- [Architecture Decision Records](https://adr.github.io/)

---

**Last Updated**: January 2025
**Version**: 2.0.0
