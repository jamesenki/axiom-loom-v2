"""
Unit tests for Documentation Agent
"""
import pytest
from unittest.mock import Mock
from packages.agents.documentation import DocumentationAgent


@pytest.mark.unit
@pytest.mark.asyncio
async def test_documentation_execute_success(
    documentation_agent, sample_architecture, mock_langchain_llm
):
    """Test successful documentation generation"""
    readme_response = Mock()
    readme_response.content = "# Vehicle Diagnostics API\\n\\nComprehensive API for vehicle diagnostics..."

    api_docs_response = Mock()
    api_docs_response.content = "# API Documentation\\n\\n## Endpoints\\n### POST /vehicles"

    architecture_docs_response = Mock()
    architecture_docs_response.content = "# Architecture Documentation\\n\\n## Overview\\nSystem architecture..."

    runbook_response = Mock()
    runbook_response.content = "# Runbook\\n\\n## Deployment\\n### Prerequisites"

    mock_langchain_llm.ainvoke.side_effect = [
        readme_response,
        api_docs_response,
        architecture_docs_response,
        runbook_response,
    ]

    result = await documentation_agent.execute({
        "project_id": "test-123",
        "architecture": sample_architecture,
        "code": {"api_code": {}},
        "infrastructure": {"docker_compose": "version: '3.8'"},
    })

    assert result["status"] == "success"
    assert result["project_id"] == "test-123"
    assert "readme" in result
    assert "api_docs" in result
    assert "architecture_docs" in result
    assert "runbook" in result


@pytest.mark.unit
@pytest.mark.asyncio
async def test_documentation_readme_generation(
    documentation_agent, sample_architecture, mock_langchain_llm
):
    """Test README generation with all sections"""
    readme_response = Mock()
    readme_response.content = """# Vehicle Diagnostics API

## Overview
Comprehensive REST API for vehicle diagnostics and OBD-II data management.

## Features
- Real-time diagnostic code reading
- OBD-II protocol support
- Multi-tenant architecture
- PostgreSQL database
- Docker deployment

## Tech Stack
- FastAPI (Python 3.11)
- PostgreSQL 15
- Redis 7
- Docker & Docker Compose

## Getting Started

### Prerequisites
- Docker & Docker Compose
- Python 3.11+

### Installation
```bash
git clone https://github.com/example/vehicle-diagnostics-api.git
cd vehicle-diagnostics-api
docker-compose up -d
```

### Configuration
Set the following environment variables:
- `DATABASE_URL`: PostgreSQL connection string
- `REDIS_URL`: Redis connection string

## API Documentation
Visit `/docs` for interactive API documentation.

## Testing
```bash
pytest tests/
```

## License
MIT"""

    mock_langchain_llm.ainvoke.return_value = readme_response

    result = await documentation_agent.execute({
        "project_id": "test-123",
        "architecture": sample_architecture,
        "code": {"api_code": {}},
        "infrastructure": {"docker_compose": "version: '3.8'"},
    })

    readme = result["readme"]
    assert "# Vehicle Diagnostics API" in readme
    assert "## Overview" in readme
    assert "## Features" in readme
    assert "## Tech Stack" in readme
    assert "## Getting Started" in readme
    assert "FastAPI" in readme
    assert "PostgreSQL" in readme


@pytest.mark.unit
@pytest.mark.asyncio
async def test_documentation_api_docs_generation(
    documentation_agent, sample_architecture, mock_langchain_llm
):
    """Test API documentation generation"""
    readme_response = Mock()
    readme_response.content = "# README"

    api_docs_response = Mock()
    api_docs_response.content = """# API Documentation

## Authentication
All endpoints require JWT authentication via Bearer token.

## Endpoints

### POST /api/v1/vehicles
Create a new vehicle.

**Request Body:**
```json
{
  "vin": "1HGBH41JXMN109186",
  "make": "Honda",
  "model": "Accord",
  "year": 2021
}
```

**Response:**
```json
{
  "id": "uuid",
  "vin": "1HGBH41JXMN109186",
  "make": "Honda",
  "model": "Accord",
  "year": 2021
}
```

### GET /api/v1/vehicles/{vehicle_id}/diagnostics
Get diagnostic data for a vehicle.

**Response:**
```json
[
  {
    "id": "uuid",
    "diagnostic_codes": ["P0300", "P0420"],
    "timestamp": "2024-01-15T10:30:00Z"
  }
]
```"""

    mock_langchain_llm.ainvoke.side_effect = [readme_response, api_docs_response]

    result = await documentation_agent.execute({
        "project_id": "test-123",
        "architecture": sample_architecture,
        "code": {"api_code": {}},
        "infrastructure": {"docker_compose": "version: '3.8'"},
    })

    api_docs = result["api_docs"]
    assert "# API Documentation" in api_docs
    assert "## Authentication" in api_docs
    assert "## Endpoints" in api_docs
    assert "POST /api/v1/vehicles" in api_docs
    assert "GET /api/v1/vehicles" in api_docs
    assert "Request Body" in api_docs or "Response" in api_docs


@pytest.mark.unit
@pytest.mark.asyncio
async def test_documentation_runbook_generation(
    documentation_agent, sample_architecture, mock_langchain_llm
):
    """Test runbook generation"""
    mock_responses = [
        Mock(content="# README"),
        Mock(content="# API Docs"),
        Mock(content="# Architecture"),
        Mock(content="""# Runbook

## Deployment

### Prerequisites
- Docker & Docker Compose installed
- PostgreSQL 15+
- Python 3.11+

### Deployment Steps
1. Clone the repository
2. Configure environment variables
3. Run `docker-compose up -d`
4. Run database migrations: `alembic upgrade head`
5. Verify deployment: `curl http://localhost:8000/health`

## Monitoring

### Health Checks
- `/health`: Application health status
- `/metrics`: Prometheus metrics

### Logs
```bash
docker-compose logs -f api
```

## Troubleshooting

### Database Connection Issues
1. Check DATABASE_URL environment variable
2. Verify PostgreSQL is running: `docker-compose ps db`
3. Check database logs: `docker-compose logs db`

### High Memory Usage
1. Check Redis memory usage
2. Review database query performance
3. Scale horizontally if needed"""),
    ]

    mock_langchain_llm.ainvoke.side_effect = mock_responses

    result = await documentation_agent.execute({
        "project_id": "test-123",
        "architecture": sample_architecture,
        "code": {"api_code": {}},
        "infrastructure": {"docker_compose": "version: '3.8'"},
    })

    runbook = result["runbook"]
    assert "# Runbook" in runbook
    assert "## Deployment" in runbook
    assert "## Monitoring" in runbook or "## Troubleshooting" in runbook
    assert "docker-compose" in runbook


@pytest.mark.unit
@pytest.mark.asyncio
async def test_documentation_missing_inputs(
    documentation_agent, mock_langchain_llm
):
    """Test handling of missing required inputs"""
    result = await documentation_agent.execute({
        "project_id": "test-123",
    })

    assert result["status"] == "error"
    assert "error" in result


@pytest.mark.unit
@pytest.mark.asyncio
async def test_documentation_llm_exception(
    documentation_agent, sample_architecture, mock_langchain_llm
):
    """Test handling of LLM API exception"""
    mock_langchain_llm.ainvoke.side_effect = Exception("LLM API error")

    result = await documentation_agent.execute({
        "project_id": "test-123",
        "architecture": sample_architecture,
        "code": {"api_code": {}},
        "infrastructure": {"docker_compose": "version: '3.8'"},
    })

    assert result["status"] == "error"
    assert "error" in result
