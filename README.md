# AXIOM-LOOM v2.0: Autonomous Architecture Generation System

**Status**: 🚧 In Development - Phase 1: Foundation
**Version**: 2.0-alpha
**Started**: October 2025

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
| **Testing** | Manual | Automated (80%+ coverage) |
| **Deployment** | Manual | docker-compose (local) |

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

# Run tests
docker-compose exec api pytest
docker-compose exec web npm test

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

## Current Status: Phase 1 - Foundation

### Week 1-2: Project Setup ✅
- [x] Create repository structure
- [x] Initialize monorepo
- [ ] Configure CI/CD
- [ ] Docker Compose dev environment
- [ ] Documentation site

### Week 3-4: API Gateway (In Progress)
- [ ] FastAPI application
- [ ] Database models
- [ ] User authentication
- [ ] Project CRUD endpoints

### Week 5-6: Workflow Engine (Upcoming)
- [ ] Temporal setup
- [ ] Basic workflow
- [ ] Workflow status API

### Week 7-8: First Agent (Upcoming)
- [ ] Project Architect Agent
- [ ] LangChain integration
- [ ] C4 diagram generation

---

## Documentation

- [Planning Documents](../axiom-loom/docs/) - Original v2.0 specifications
- [V2 Specification Revisions](../axiom-loom/docs/V2_SPECIFICATION_REVISIONS.md) - Local development focus changes
- [Implementation Checklist](../axiom-loom/docs/V2_IMPLEMENTATION_CHECKLIST_REVISED.md) - Phase-by-phase tasks
- [Architecture](docs/ARCHITECTURE.md) - System architecture (TBD)
- [API Documentation](docs/API.md) - API reference (TBD)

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

- **Phase 1**: Foundation (Months 1-2) - 🚧 In Progress
- **Phase 2**: Multi-Agent Orchestration (Months 3-4) - ⏳ Upcoming
- **Phase 3**: Web UI (Month 5) - ⏳ Upcoming
- **Phase 4**: Local Testing & Quality (Months 6-7) - ⏳ Upcoming
- **Phase 5**: Advanced Features (Future) - ⏳ Optional

**Estimated Completion**: Q2 2026

---

**Built with ❤️ using AI-assisted development**
- GitHub Copilot
- Claude Code
- LangChain
- OpenAI GPT-4

---

*For the original AXIOM-LOOM v1.0, see [axiom-loom](../axiom-loom/)*
