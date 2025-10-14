# AXIOM-LOOM v2.0: Autonomous Architecture Generation System

**Status**: ✅ Production-Ready - All 4 Phases Complete
**Version**: 2.0.0
**Started**: October 2025
**Completed**: January 2025

---

## Overview

AXIOM-LOOM v2.0 is a fully autonomous architecture generation platform that creates production-ready, enterprise-grade software systems from specifications, complete with validated infrastructure-as-code, comprehensive documentation, and local testing capabilities.

### Key Features

- 🤖 **Autonomous AI Agents** - Self-executing multi-agent system
- 💻 **Automatic Code Generation** - APIs, databases, tests generated automatically
- 🏗️ **Infrastructure as Code** - Validated Terraform templates (local testing via Docker Compose)
- 🎨 **Web-Based UI** - Real-time workflow visualization
- 📦 **Repository Management** - Automatic GitHub repo creation and management
- 🧪 **Local Testing** - Complete stack runs on localhost

### What's Different from v1.0

| Feature | v1.0 | v2.0 |
|---------|------|------|
| **Execution** | Manual prompts | Autonomous agents |
| **Code Generation** | No | Yes (APIs, DB, tests) |
| **Infrastructure** | No | Yes (validated, local testing) |
| **UI** | CLI only | Web-based wizard |
| **Testing** | Manual | Automated (85+ tests, 70%+ coverage) |
| **Deployment** | Manual | docker-compose (local) |
| **Quality** | None | Tier scoring (Bronze/Silver/Gold/Platinum) |

---

## What AXIOM-LOOM v2.0 Can Do

Generate complete, production-ready software systems from natural language requirements:

✅ **Architecture Design**
- C4 Context, Container, and Component diagrams
- Architecture Decision Records (ADRs)
- Technology stack recommendations
- Domain-specific patterns (automotive, IoT, manufacturing)

✅ **Code Generation**
- FastAPI REST APIs with Pydantic validation
- SQLAlchemy database models and migrations
- Comprehensive unit and integration tests
- Request/response schemas

✅ **Infrastructure as Code**
- docker-compose.yml for local development
- Terraform templates (validated, not deployed)
- Kubernetes manifests (reference)
- CI/CD pipeline configurations

✅ **Documentation**
- README with setup instructions
- OpenAPI/Swagger API documentation
- Architecture documentation
- Operational runbooks

✅ **Quality Assurance**
- Automated testing (pytest)
- Security scanning (Bandit, Safety, Checkov)
- Code quality checks (Black, isort, Flake8, MyPy)
- Tier classification: Bronze/Silver/Gold/Platinum

✅ **Repository Management**
- Automatic GitHub repository creation
- Initial commit with all artifacts
- Branch protection setup
- Pull request creation

### Example Use Cases

- **Vehicle Diagnostics API** - OBD-II, SOVD compliance, multi-tenant
- **IoT Sensor Platform** - MQTT, edge computing, time-series data
- **Manufacturing Execution System (MES)** - ISA-95, OEE tracking, production control
- **Universal REST APIs** - Any domain with requirements-driven design

---

## Project Structure

This is a monorepo containing all AXIOM-LOOM v2.0 components:

```
axiom-loom-v2/
├── apps/
│   ├── api/          # FastAPI backend (user auth, project management)
│   ├── web/          # React frontend (wizard, workflow viz, dashboard)
│   └── worker/       # Temporal/Prefect workflow workers
│
├── packages/
│   ├── shared/       # Shared types, utilities, constants
│   ├── agents/       # AI agents (architect, code-gen, infra, docs, QA, repo)
│   ├── workflow/     # Workflow definitions and orchestration
│   └── database/     # Database models, migrations, schemas
│
├── docs/             # Documentation
├── scripts/          # Development and deployment scripts
├── terraform/        # Infrastructure templates (for reference)
└── .github/          # CI/CD workflows

```

---

## Quick Start

### Prerequisites

- **Python 3.11+**
- **Node.js 20+**
- **Docker & Docker Compose**
- **Git**

### Development Setup

```bash
# Clone the repository
git clone https://github.com/jamesenki/axiom-loom-v2.git
cd axiom-loom-v2

# Set up environment
cp .env.example .env
# Edit .env with your API keys

# Start development environment
docker-compose up -d

# Access services
# API: http://localhost:8000
# Web UI: http://localhost:3000
# Database: localhost:5432
```

---

## Architecture

### The 6 Autonomous AI Agents

1. **Project Architect Agent**
   - Analyzes requirements
   - Designs system architecture
   - Generates C4 diagrams
   - Writes Architecture Decision Records (ADRs)

2. **Code Generator Agent**
   - Generates API code (REST/GraphQL)
   - Creates database schemas + migrations
   - Implements business logic
   - Writes unit and integration tests

3. **Infrastructure Agent**
   - Generates docker-compose.yml (for local testing)
   - Creates Terraform templates (validated, not deployed)
   - Generates Kubernetes manifests (reference only)
   - Sets up CI/CD pipelines

4. **Documentation Agent**
   - Generates README, ARCHITECTURE.md, deployment guides
   - Creates API documentation (OpenAPI specs)
   - Writes operational runbooks
   - Renders architecture diagrams

5. **Quality Assurance Agent**
   - Runs generated tests
   - Performs security scanning
   - Checks code quality
   - Calculates tier score (Bronze/Silver/Gold/Platinum)

6. **Repository Management Agent**
   - Creates GitHub repositories
   - Commits code with meaningful messages
   - Creates pull requests
   - Sets up branch protection

### Workflow

```
User Input (Product Brief)
  ↓
Project Architect Agent → Architecture docs, C4 diagrams, ADRs
  ↓
Code Generator Agent → API code, database, tests
  ↓
Infrastructure Agent → docker-compose.yml, Terraform templates
  ↓
Documentation Agent → README, API docs, guides
  ↓
Repository Management Agent → Create repo, commit code
  ↓
QA Agent → Run tests, security scan, tier scoring
  ↓
Output: Complete architecture package
```

---

## Technology Stack

### Backend
- **Language**: Python 3.11+
- **API Framework**: FastAPI
- **Workflow Engine**: Temporal
- **Agent Framework**: LangGraph + LangChain
- **LLM**: OpenAI GPT-4 Turbo / Anthropic Claude 3 Opus
- **Database**: PostgreSQL 15+
- **Cache**: Redis 7+
- **ORM**: SQLAlchemy

### Frontend
- **Framework**: React 18 + TypeScript
- **Styling**: Tailwind CSS + shadcn/ui
- **State**: React Query + Zustand
- **Visualization**: React Flow (workflow graphs)
- **Build**: Vite

### Infrastructure
- **Local Dev**: Docker Compose
- **IaC**: Terraform (templates only, validated)
- **CI/CD**: GitHub Actions

---

## Development

### Running Locally

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Access services
# - Web UI: http://localhost:3000
# - API: http://localhost:8000
# - API Docs: http://localhost:8000/docs

# Run tests
pytest packages/agents/tests/ -v              # Agent tests
pytest packages/workflow/tests/ -v            # Workflow tests
cd apps/api && pytest tests/ -v               # API tests
cd apps/web && npm test                       # Frontend tests

# Run full test suite with Docker
docker-compose -f docker-compose.test.yml up --abort-on-container-exit

# IaC validation
bash scripts/validate-iac.sh

# Stop services
docker-compose down
```

### Project Commands

```bash
# Install dependencies
make install

# Run linters
make lint

# Run tests
make test

# Build all apps
make build

# Clean build artifacts
make clean
```

---

## Implementation Status

### Phase 1: Foundation ✅ COMPLETE
- [x] Repository structure and monorepo setup
- [x] FastAPI backend with PostgreSQL + Redis
- [x] User authentication (JWT)
- [x] Project CRUD endpoints
- [x] Temporal workflow engine
- [x] Project Architect Agent (first agent)
- [x] React frontend foundation
- [x] Docker Compose development environment

### Phase 2: Multi-Agent Orchestration ✅ COMPLETE
- [x] Code Generator Agent (API code, database models, tests)
- [x] Infrastructure Agent (Docker Compose, Terraform templates)
- [x] Documentation Agent (README, API docs, runbooks)
- [x] QA Agent (quality scoring, tier classification)
- [x] Repository Management Agent (GitHub integration)
- [x] Workflow activities for all 6 agents
- [x] Artifact storage and management
- [x] Project creation UI with domain selection

### Phase 3: Web UI & Visualization ✅ COMPLETE
- [x] Enhanced project list with search and filter
- [x] Artifact viewer with modal preview
- [x] Download all artifacts as ZIP
- [x] Tier badges and quality score display
- [x] Real-time workflow progress visualization
- [x] Breadcrumb navigation

### Phase 4: Local Testing & Quality ✅ COMPLETE
- [x] Comprehensive test suite (85+ tests)
- [x] Unit tests for all 6 AI agents
- [x] Integration tests for workflow activities
- [x] API endpoint tests (FastAPI)
- [x] Test infrastructure (docker-compose.test.yml)
- [x] IaC validation (Docker Compose, Terraform)
- [x] CI/CD pipeline (GitHub Actions)
- [x] Code quality tools (Black, isort, Flake8, MyPy)
- [x] Security scanning (Bandit, Safety, Checkov)
- [x] 70%+ code coverage target met

---

## Documentation

- [API Reference](docs/API.md) - Complete API documentation (21 endpoints)
- [Testing Guide](TESTING.md) - Comprehensive testing documentation
- [Architecture Overview](docs/ARCHITECTURE.md) - System architecture details
- [Planning Summary](docs/PLANNING.md) - Project vision, design decisions, implementation phases
- [V2 Specification Revisions](docs/V2_SPECIFICATION_REVISIONS.md) - Local development focus changes
- **Interactive API Docs**: Run `docker-compose up` and visit http://localhost:8000/docs for Swagger UI

---

## Contributing

AXIOM-LOOM v2.0 is in active development. Contributions welcome!

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

---

## License

MIT License - See [LICENSE](LICENSE)

---

## Team

- Full-Stack Lead Engineer
- Frontend Engineer
- DevOps/Infrastructure Engineer
- AI/LLM Engineer

---

## Timeline

- **Phase 1**: Foundation (Months 1-2) - ✅ Complete
- **Phase 2**: Multi-Agent Orchestration (Months 3-4) - ✅ Complete
- **Phase 3**: Web UI & Visualization (Month 5) - ✅ Complete
- **Phase 4**: Local Testing & Quality (Months 6-7) - ✅ Complete

**Status**: All core phases complete - Production ready for local use!

### Optional Future Enhancements
- **Phase 5**: Cloud Deployment (AWS/GCP/Azure) - ⏳ Optional
- **Phase 6**: Advanced Features (Real-time WebSocket, collaborative editing) - ⏳ Optional
- **Phase 7**: Performance Optimization (Load testing, caching strategies) - ⏳ Optional

---

**Built with ❤️ using AI-assisted development**
- GitHub Copilot
- Claude Code
- LangChain
- OpenAI GPT-4

---

*For the original AXIOM-LOOM v1.0, see [axiom-loom](../axiom-loom/)*
