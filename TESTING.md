# AXIOM-LOOM v2.0 - Testing Guide

## Overview

AXIOM-LOOM v2.0 has a comprehensive testing strategy covering all layers:
- **Unit Tests**: Individual component testing (agents, utilities)
- **Integration Tests**: Workflow activities and API endpoints
- **IaC Validation**: Infrastructure as Code validation
- **Security Scanning**: Automated security analysis
- **CI/CD**: Automated testing on every commit

## Test Coverage Goals

- **Overall Coverage**: 70%+ code coverage
- **Agent Tests**: 80%+ coverage
- **API Tests**: 75%+ coverage
- **Workflow Tests**: 70%+ coverage

## Running Tests Locally

### 1. Agent Unit Tests

Test all 6 AI agents (Project Architect, Code Generator, Infrastructure, Documentation, QA, Repository Management):

```bash
# Run all agent tests
pytest packages/agents/tests/ -v

# Run specific agent test
pytest packages/agents/tests/test_project_architect.py -v

# Run with coverage
pytest packages/agents/tests/ -v --cov=packages.agents --cov-report=html

# Run only unit tests (skip slow integration tests)
pytest packages/agents/tests/ -v -m "unit"
```

### 2. Workflow Integration Tests

Test workflow activities and orchestration:

```bash
# Run workflow tests
pytest packages/workflow/tests/ -v

# Run with database
docker-compose -f docker-compose.test.yml up test-db test-redis -d
pytest packages/workflow/tests/ -v --cov=packages.workflow
docker-compose -f docker-compose.test.yml down
```

### 3. API Endpoint Tests

Test FastAPI endpoints:

```bash
cd apps/api

# Run all API tests
pytest tests/ -v

# Run specific test file
pytest tests/test_auth.py -v

# Run with coverage
pytest tests/ -v --cov=app --cov-report=html

# Run database tests
docker-compose -f ../../docker-compose.test.yml up test-db -d
pytest tests/ -v
docker-compose -f ../../docker-compose.test.yml down
```

### 4. Frontend Tests

Test React components:

```bash
cd apps/web

# Run tests
npm test

# Run with coverage
npm test -- --coverage

# Run in watch mode
npm test -- --watch
```

### 5. Full Test Suite with Docker

Run all tests in isolated Docker environment:

```bash
# Run all tests
docker-compose -f docker-compose.test.yml up --abort-on-container-exit

# Run specific test service
docker-compose -f docker-compose.test.yml up test-agents
docker-compose -f docker-compose.test.yml up test-workflow
docker-compose -f docker-compose.test.yml up test-api

# Clean up
docker-compose -f docker-compose.test.yml down -v
```

## IaC Validation

Validate infrastructure code (Docker Compose, Terraform):

```bash
# Run validation script
bash scripts/validate-iac.sh

# Manual Docker Compose validation
docker-compose -f docker-compose.yml config
docker-compose -f docker-compose.test.yml config

# Manual Terraform validation (if terraform files exist)
cd <terraform-directory>
terraform init
terraform validate
terraform fmt -check
tflint
checkov -d .
```

## Security Scanning

### Bandit - Python Security

```bash
# Scan Python code for security issues
bandit -r packages/ apps/api/ -f json -o bandit-report.json

# Scan with high severity only
bandit -r packages/ apps/api/ -ll
```

### Safety - Dependency Vulnerability Scanning

```bash
# Check for known vulnerabilities in dependencies
safety check

# Generate report
safety check --json > safety-report.json
```

### Checkov - IaC Security

```bash
# Scan Docker Compose
checkov -f docker-compose.yml

# Scan Terraform
checkov -d <terraform-directory>

# Scan all IaC
checkov --directory . --framework terraform,docker_compose
```

## Test Structure

### Agent Tests (`packages/agents/tests/`)

```
packages/agents/tests/
├── __init__.py
├── conftest.py                      # Shared fixtures
├── test_project_architect.py        # Project Architect Agent tests
├── test_code_generator.py           # Code Generator Agent tests
├── test_infrastructure.py           # Infrastructure Agent tests
├── test_documentation.py            # Documentation Agent tests
├── test_qa.py                       # QA Agent tests
└── test_repository.py               # Repository Management Agent tests
```

Each test file includes:
- ✅ Successful execution tests
- ❌ Error handling tests
- 🔧 Edge case tests
- 🧪 Domain-specific pattern tests

### Workflow Tests (`packages/workflow/tests/`)

```
packages/workflow/tests/
├── __init__.py
└── test_activities.py               # Activity integration tests
```

Tests workflow activities:
- Individual activity execution
- Error propagation
- Full workflow chain simulation

### API Tests (`apps/api/tests/`)

```
apps/api/tests/
├── __init__.py
├── conftest.py                      # FastAPI test fixtures
├── test_auth.py                     # Authentication endpoints
├── test_projects.py                 # Project CRUD endpoints
├── test_workflows.py                # Workflow endpoints
└── test_artifacts.py                # Artifact endpoints
```

## Test Markers

Use pytest markers to run specific test categories:

```bash
# Unit tests only (fast, no external dependencies)
pytest -m "unit"

# Integration tests (requires database/redis)
pytest -m "integration"

# Slow tests
pytest -m "slow"

# Tests requiring actual LLM API
pytest -m "requires_llm"
```

## Mocking Strategy

### LLM Mocking

All agent tests mock LLM responses using `mock_langchain_llm` fixture:

```python
@pytest.mark.asyncio
async def test_agent(agent, mock_langchain_llm):
    mock_response = Mock()
    mock_response.content = '{"result": "data"}'
    mock_langchain_llm.ainvoke.return_value = mock_response

    result = await agent.execute({"input": "data"})
    assert result["status"] == "success"
```

### Database Mocking

API tests use SQLite in-memory database:

```python
@pytest.fixture
def db_session():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    yield db
    Base.metadata.drop_all(bind=engine)
```

## CI/CD Pipeline

GitHub Actions runs on every push/PR:

1. **Code Quality** - Black, isort, Flake8, MyPy
2. **Security Scanning** - Bandit, Safety, Checkov
3. **Agent Tests** - All 6 agent unit tests
4. **Workflow Tests** - Integration tests with PostgreSQL/Redis
5. **API Tests** - FastAPI endpoint tests with test database
6. **Frontend Tests** - React component tests
7. **IaC Validation** - Docker Compose and Terraform validation
8. **Build** - Docker image builds (main branch only)

View results: [GitHub Actions](https://github.com/your-org/axiom-loom-v2/actions)

## Coverage Reports

After running tests with coverage:

```bash
# View HTML coverage report
open htmlcov/index.html

# View terminal coverage summary
pytest --cov=packages.agents --cov-report=term-missing
```

Coverage reports show:
- Line coverage percentage
- Missing lines
- Branch coverage
- File-by-file breakdown

## Troubleshooting

### Tests Fail with "Module not found"

```bash
# Set PYTHONPATH
export PYTHONPATH=/path/to/axiom-loom-v2:$PYTHONPATH

# Or install in development mode
pip install -e .
```

### Database Connection Errors

```bash
# Ensure test database is running
docker-compose -f docker-compose.test.yml up test-db -d

# Check connection
psql postgresql://test_user:test_password@localhost:5433/axiom_loom_test
```

### LLM API Errors

Set test API keys:

```bash
export OPENAI_API_KEY=test-key
export ANTHROPIC_API_KEY=test-key
```

### Docker Test Issues

```bash
# Clean up and rebuild
docker-compose -f docker-compose.test.yml down -v
docker-compose -f docker-compose.test.yml build --no-cache
docker-compose -f docker-compose.test.yml up
```

## Best Practices

1. **Write tests first** - TDD approach for new features
2. **Mock external services** - LLM APIs, GitHub, etc.
3. **Use fixtures** - Reusable test data
4. **Clear test names** - `test_feature_succeeds_when_condition`
5. **Arrange-Act-Assert** - Clear test structure
6. **One assertion per test** - Focus on single behavior
7. **Clean up resources** - Use fixtures with cleanup
8. **Test error paths** - Not just happy paths

## Continuous Improvement

- **Monitor coverage** - Aim for 70%+ overall
- **Review test failures** - Don't ignore intermittent failures
- **Add regression tests** - For every bug fix
- **Refactor tests** - Keep them maintainable
- **Update documentation** - Keep this guide current

## Resources

- [Pytest Documentation](https://docs.pytest.org/)
- [FastAPI Testing](https://fastapi.tiangolo.com/tutorial/testing/)
- [React Testing Library](https://testing-library.com/docs/react-testing-library/intro/)
- [Checkov](https://www.checkov.io/1.Welcome/Quick%20Start.html)
- [Bandit](https://bandit.readthedocs.io/)
