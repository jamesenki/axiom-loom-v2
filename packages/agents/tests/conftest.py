"""
Pytest configuration and fixtures for agent testing
"""
import pytest
import os
from unittest.mock import Mock, AsyncMock, patch
from typing import Dict, Any
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool

# Set test environment variables
os.environ["OPENAI_API_KEY"] = "test-key"
os.environ["ANTHROPIC_API_KEY"] = "test-key"
os.environ["DATABASE_URL"] = "sqlite:///:memory:"


@pytest.fixture
def mock_llm_response():
    """Mock LLM response for testing"""
    def _create_response(content: str):
        mock_response = Mock()
        mock_response.content = content
        return mock_response
    return _create_response


@pytest.fixture
def mock_langchain_llm(mock_llm_response):
    """Mock LangChain LLM"""
    with patch("langchain_openai.ChatOpenAI") as mock_openai, \
         patch("langchain_anthropic.ChatAnthropic") as mock_anthropic:

        # Create mock LLM that returns structured responses
        mock_llm = AsyncMock()
        mock_llm.ainvoke = AsyncMock()

        mock_openai.return_value = mock_llm
        mock_anthropic.return_value = mock_llm

        yield mock_llm


@pytest.fixture
def sample_requirements():
    """Sample project requirements for testing"""
    return """
    Build a Vehicle Diagnostics API for automotive service centers.

    Requirements:
    1. REST API for vehicle diagnostic data
    2. Support for OBD-II protocols
    3. Real-time diagnostic code reading
    4. Historical diagnostic data storage
    5. Multi-tenant support for service centers
    6. Authentication and authorization
    7. PostgreSQL database
    8. Docker deployment
    """


@pytest.fixture
def sample_architecture():
    """Sample architecture result from Project Architect Agent"""
    return {
        "project_id": "test-project-123",
        "domain": "automotive",
        "status": "success",
        "c4_context": "# C4 Context Diagram\n\n## System Context\nVehicle Diagnostics API serves automotive service centers...",
        "c4_container": "# C4 Container Diagram\n\n## Containers\n- API Server (FastAPI)\n- PostgreSQL Database\n- Redis Cache",
        "c4_component": "# C4 Component Diagram\n\n## Components\n- Authentication Service\n- Diagnostics Service\n- Vehicle Service",
        "technology_stack": {
            "backend": "FastAPI (Python 3.11)",
            "database": "PostgreSQL 15",
            "cache": "Redis 7",
            "api_framework": "FastAPI with Pydantic",
            "authentication": "JWT with OAuth2",
        },
        "adr_summary": [
            {
                "title": "ADR-001: Use FastAPI for REST API",
                "status": "accepted",
                "context": "Need high-performance async API framework",
                "decision": "Use FastAPI with async/await",
                "consequences": "Better performance, native async support",
            },
            {
                "title": "ADR-002: PostgreSQL for Data Storage",
                "status": "accepted",
                "context": "Need relational database with JSONB support",
                "decision": "Use PostgreSQL 15",
                "consequences": "Mature, scalable, JSONB support",
            },
        ],
        "domain_patterns": [
            "Multi-tenancy with tenant_id isolation",
            "Event-driven architecture for diagnostics",
            "CQRS for read-heavy diagnostic queries",
        ],
    }


@pytest.fixture
def sample_database_models():
    """Sample database models for testing"""
    return [
        {
            "name": "Vehicle",
            "fields": [
                {"name": "id", "type": "UUID", "primary_key": True},
                {"name": "vin", "type": "String", "unique": True, "nullable": False},
                {"name": "make", "type": "String", "nullable": False},
                {"name": "model", "type": "String", "nullable": False},
                {"name": "year", "type": "Integer", "nullable": False},
                {"name": "tenant_id", "type": "UUID", "nullable": False},
            ],
            "relationships": [
                {"name": "diagnostics", "target": "DiagnosticSession", "relationship_type": "one_to_many"}
            ],
        },
        {
            "name": "DiagnosticSession",
            "fields": [
                {"name": "id", "type": "UUID", "primary_key": True},
                {"name": "vehicle_id", "type": "UUID", "foreign_key": "vehicles.id", "nullable": False},
                {"name": "diagnostic_codes", "type": "JSONB", "nullable": False},
                {"name": "timestamp", "type": "DateTime", "nullable": False},
            ],
        },
    ]


@pytest.fixture
def sample_api_endpoints():
    """Sample API endpoints for testing"""
    return [
        {
            "path": "/api/v1/vehicles",
            "method": "POST",
            "summary": "Create vehicle",
            "request_model": "VehicleCreate",
            "response_model": "Vehicle",
        },
        {
            "path": "/api/v1/vehicles/{vehicle_id}/diagnostics",
            "method": "GET",
            "summary": "Get vehicle diagnostics",
            "response_model": "List[DiagnosticSession]",
        },
    ]


@pytest.fixture
def sample_infrastructure_components():
    """Sample infrastructure components for testing"""
    return [
        {
            "name": "api",
            "type": "service",
            "image": "python:3.11-slim",
            "ports": ["8000:8000"],
            "environment": {
                "DATABASE_URL": "postgresql://user:pass@db:5432/vehicledb",
            },
        },
        {
            "name": "db",
            "type": "database",
            "image": "postgres:15",
            "environment": {
                "POSTGRES_DB": "vehicledb",
                "POSTGRES_USER": "user",
                "POSTGRES_PASSWORD": "pass",
            },
        },
    ]


@pytest.fixture
def mock_db_session():
    """Mock database session for testing"""
    mock_session = Mock(spec=Session)
    mock_session.add = Mock()
    mock_session.commit = Mock()
    mock_session.query = Mock()
    mock_session.close = Mock()
    return mock_session


@pytest.fixture
def mock_artifact_storage():
    """Mock artifact storage functions"""
    with patch("packages.workflow.artifact_storage.save_artifact") as mock_save:
        mock_save.return_value = Mock(id="artifact-123", name="test-artifact.md")
        yield mock_save


@pytest.fixture
async def project_architect_agent():
    """Create ProjectArchitectAgent instance for testing"""
    from packages.agents.project_architect import ProjectArchitectAgent
    return ProjectArchitectAgent()


@pytest.fixture
async def code_generator_agent():
    """Create CodeGeneratorAgent instance for testing"""
    from packages.agents.code_generator import CodeGeneratorAgent
    return CodeGeneratorAgent()


@pytest.fixture
async def infrastructure_agent():
    """Create InfrastructureAgent instance for testing"""
    from packages.agents.infrastructure import InfrastructureAgent
    return InfrastructureAgent()


@pytest.fixture
async def documentation_agent():
    """Create DocumentationAgent instance for testing"""
    from packages.agents.documentation import DocumentationAgent
    return DocumentationAgent()


@pytest.fixture
async def qa_agent():
    """Create QAAgent instance for testing"""
    from packages.agents.qa import QAAgent
    return QAAgent()


@pytest.fixture
async def repository_agent():
    """Create RepositoryManagementAgent instance for testing"""
    from packages.agents.repository import RepositoryManagementAgent
    return RepositoryManagementAgent()


# Pytest configuration
def pytest_configure(config):
    """Configure pytest with custom markers"""
    config.addinivalue_line("markers", "unit: Unit tests")
    config.addinivalue_line("markers", "integration: Integration tests")
    config.addinivalue_line("markers", "slow: Slow-running tests")
    config.addinivalue_line("markers", "requires_llm: Tests that require actual LLM API")
