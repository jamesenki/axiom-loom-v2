"""
Unit tests for Project Architect Agent
"""
import pytest
from unittest.mock import Mock, AsyncMock, patch
from packages.agents.project_architect import ProjectArchitectAgent, ArchitectureResult


@pytest.mark.unit
@pytest.mark.asyncio
async def test_project_architect_execute_success(
    project_architect_agent, sample_requirements, mock_langchain_llm
):
    """Test successful project architecture generation"""
    # Mock LLM response with valid architecture
    mock_response = Mock()
    mock_response.content = """{
        "domain": "automotive",
        "technology_stack": {
            "backend": "FastAPI",
            "database": "PostgreSQL",
            "cache": "Redis"
        },
        "c4_context": "# Context Diagram\\nSystem overview...",
        "c4_container": "# Container Diagram\\nContainers...",
        "c4_component": "# Component Diagram\\nComponents...",
        "adr_summary": [
            {
                "title": "ADR-001: Use FastAPI",
                "status": "accepted",
                "context": "Need async framework",
                "decision": "Use FastAPI",
                "consequences": "Better performance"
            }
        ],
        "domain_patterns": ["Multi-tenancy", "Event-driven"]
    }"""

    mock_langchain_llm.ainvoke.return_value = mock_response

    # Execute agent
    result = await project_architect_agent.execute({
        "project_id": "test-123",
        "requirements": sample_requirements,
        "domain": "automotive",
    })

    # Assertions
    assert result["status"] == "success"
    assert result["project_id"] == "test-123"
    assert result["domain"] == "automotive"
    assert "c4_context" in result
    assert "c4_container" in result
    assert "c4_component" in result
    assert "technology_stack" in result
    assert "adr_summary" in result
    assert len(result["adr_summary"]) > 0
    assert "domain_patterns" in result


@pytest.mark.unit
@pytest.mark.asyncio
async def test_project_architect_automotive_patterns(
    project_architect_agent, mock_langchain_llm
):
    """Test automotive domain-specific patterns"""
    requirements = "Build a SOVD-compliant vehicle diagnostic API with OBD-II support"

    mock_response = Mock()
    mock_response.content = """{
        "domain": "automotive",
        "technology_stack": {"backend": "FastAPI", "database": "PostgreSQL"},
        "c4_context": "# Context\\nSOVD API",
        "c4_container": "# Container\\nAPI + DB",
        "c4_component": "# Component\\nDiagnostics",
        "adr_summary": [{"title": "ADR-001", "status": "accepted", "context": "SOVD", "decision": "FastAPI", "consequences": "Good"}],
        "domain_patterns": ["SOVD compliance", "OBD-II protocol", "ISO 14229 UDS"]
    }"""

    mock_langchain_llm.ainvoke.return_value = mock_response

    result = await project_architect_agent.execute({
        "project_id": "auto-123",
        "requirements": requirements,
        "domain": "automotive",
    })

    assert result["domain"] == "automotive"
    assert any("SOVD" in pattern or "OBD" in pattern for pattern in result.get("domain_patterns", []))


@pytest.mark.unit
@pytest.mark.asyncio
async def test_project_architect_iot_patterns(
    project_architect_agent, mock_langchain_llm
):
    """Test IoT domain-specific patterns"""
    requirements = "Build an IoT sensor network with edge computing and MQTT"

    mock_response = Mock()
    mock_response.content = """{
        "domain": "iot",
        "technology_stack": {"backend": "FastAPI", "message_broker": "MQTT", "database": "TimescaleDB"},
        "c4_context": "# Context\\nIoT Platform",
        "c4_container": "# Container\\nEdge + Cloud",
        "c4_component": "# Component\\nSensors",
        "adr_summary": [{"title": "ADR-001", "status": "accepted", "context": "MQTT", "decision": "Use MQTT", "consequences": "Lightweight"}],
        "domain_patterns": ["MQTT messaging", "Edge computing", "Time-series data"]
    }"""

    mock_langchain_llm.ainvoke.return_value = mock_response

    result = await project_architect_agent.execute({
        "project_id": "iot-123",
        "requirements": requirements,
        "domain": "iot",
    })

    assert result["domain"] == "iot"
    assert any("MQTT" in pattern or "edge" in pattern.lower() for pattern in result.get("domain_patterns", []))


@pytest.mark.unit
@pytest.mark.asyncio
async def test_project_architect_manufacturing_patterns(
    project_architect_agent, mock_langchain_llm
):
    """Test manufacturing domain-specific patterns"""
    requirements = "Build a Manufacturing Execution System (MES) with production tracking"

    mock_response = Mock()
    mock_response.content = """{
        "domain": "manufacturing",
        "technology_stack": {"backend": "FastAPI", "database": "PostgreSQL", "queue": "RabbitMQ"},
        "c4_context": "# Context\\nMES System",
        "c4_container": "# Container\\nMES + DB",
        "c4_component": "# Component\\nProduction",
        "adr_summary": [{"title": "ADR-001", "status": "accepted", "context": "MES", "decision": "Event-driven", "consequences": "Real-time"}],
        "domain_patterns": ["ISA-95 compliance", "OEE calculation", "Production tracking"]
    }"""

    mock_langchain_llm.ainvoke.return_value = mock_response

    result = await project_architect_agent.execute({
        "project_id": "mfg-123",
        "requirements": requirements,
        "domain": "manufacturing",
    })

    assert result["domain"] == "manufacturing"
    assert any("ISA" in pattern or "OEE" in pattern or "production" in pattern.lower() for pattern in result.get("domain_patterns", []))


@pytest.mark.unit
@pytest.mark.asyncio
async def test_project_architect_invalid_json_response(
    project_architect_agent, sample_requirements, mock_langchain_llm
):
    """Test handling of invalid JSON response from LLM"""
    # Mock LLM response with invalid JSON
    mock_response = Mock()
    mock_response.content = "This is not valid JSON {broken"

    mock_langchain_llm.ainvoke.return_value = mock_response

    result = await project_architect_agent.execute({
        "project_id": "test-123",
        "requirements": sample_requirements,
        "domain": "automotive",
    })

    assert result["status"] == "error"
    assert "error" in result
    assert result["project_id"] == "test-123"


@pytest.mark.unit
@pytest.mark.asyncio
async def test_project_architect_llm_exception(
    project_architect_agent, sample_requirements, mock_langchain_llm
):
    """Test handling of LLM API exception"""
    # Mock LLM to raise exception
    mock_langchain_llm.ainvoke.side_effect = Exception("API rate limit exceeded")

    result = await project_architect_agent.execute({
        "project_id": "test-123",
        "requirements": sample_requirements,
        "domain": "automotive",
    })

    assert result["status"] == "error"
    assert "error" in result
    assert "API rate limit exceeded" in result["error"]


@pytest.mark.unit
@pytest.mark.asyncio
async def test_project_architect_missing_required_fields(
    project_architect_agent, mock_langchain_llm
):
    """Test handling of missing required input fields"""
    # Missing requirements field
    result = await project_architect_agent.execute({
        "project_id": "test-123",
        "domain": "automotive",
    })

    assert result["status"] == "error"
    assert "error" in result


@pytest.mark.unit
@pytest.mark.asyncio
async def test_project_architect_adr_generation(
    project_architect_agent, sample_requirements, mock_langchain_llm
):
    """Test ADR (Architecture Decision Record) generation"""
    mock_response = Mock()
    mock_response.content = """{
        "domain": "automotive",
        "technology_stack": {"backend": "FastAPI"},
        "c4_context": "# Context",
        "c4_container": "# Container",
        "c4_component": "# Component",
        "adr_summary": [
            {
                "title": "ADR-001: Use FastAPI for REST API",
                "status": "accepted",
                "context": "Need high-performance async API framework",
                "decision": "Use FastAPI with async/await pattern",
                "consequences": "Better performance, native async support, but steeper learning curve"
            },
            {
                "title": "ADR-002: PostgreSQL for Data Storage",
                "status": "accepted",
                "context": "Need relational database with JSONB support",
                "decision": "Use PostgreSQL 15 with JSONB for flexible schema",
                "consequences": "Mature ecosystem, excellent performance, requires more DevOps effort"
            }
        ],
        "domain_patterns": ["Multi-tenancy"]
    }"""

    mock_langchain_llm.ainvoke.return_value = mock_response

    result = await project_architect_agent.execute({
        "project_id": "test-123",
        "requirements": sample_requirements,
        "domain": "automotive",
    })

    assert len(result["adr_summary"]) >= 2
    adr = result["adr_summary"][0]
    assert "title" in adr
    assert "status" in adr
    assert "context" in adr
    assert "decision" in adr
    assert "consequences" in adr
    assert "ADR-" in adr["title"]


@pytest.mark.unit
@pytest.mark.asyncio
async def test_project_architect_c4_diagrams(
    project_architect_agent, sample_requirements, mock_langchain_llm
):
    """Test C4 diagram generation"""
    mock_response = Mock()
    mock_response.content = """{
        "domain": "automotive",
        "technology_stack": {"backend": "FastAPI"},
        "c4_context": "# C4 Context Diagram\\n\\n## System Context\\nVehicle Diagnostics API serves automotive service centers and provides real-time diagnostic capabilities.\\n\\n### External Systems\\n- Service Centers (Users)\\n- OBD-II Devices\\n- Vehicle Manufacturer APIs",
        "c4_container": "# C4 Container Diagram\\n\\n## Containers\\n1. API Server (FastAPI)\\n   - Handles REST API requests\\n   - Authentication and authorization\\n2. PostgreSQL Database\\n   - Stores diagnostic data\\n3. Redis Cache\\n   - Session management",
        "c4_component": "# C4 Component Diagram\\n\\n## API Server Components\\n1. Authentication Service\\n2. Diagnostics Service\\n3. Vehicle Service\\n4. Reporting Service",
        "adr_summary": [{"title": "ADR-001", "status": "accepted", "context": "Test", "decision": "Test", "consequences": "Test"}],
        "domain_patterns": ["Test"]
    }"""

    mock_langchain_llm.ainvoke.return_value = mock_response

    result = await project_architect_agent.execute({
        "project_id": "test-123",
        "requirements": sample_requirements,
        "domain": "automotive",
    })

    assert "c4_context" in result
    assert "c4_container" in result
    assert "c4_component" in result
    assert "# C4 Context Diagram" in result["c4_context"]
    assert "# C4 Container Diagram" in result["c4_container"]
    assert "# C4 Component Diagram" in result["c4_component"]


@pytest.mark.unit
@pytest.mark.asyncio
async def test_project_architect_technology_stack(
    project_architect_agent, sample_requirements, mock_langchain_llm
):
    """Test technology stack recommendation"""
    mock_response = Mock()
    mock_response.content = """{
        "domain": "automotive",
        "technology_stack": {
            "backend": "FastAPI (Python 3.11)",
            "database": "PostgreSQL 15",
            "cache": "Redis 7",
            "api_framework": "FastAPI with Pydantic",
            "authentication": "JWT with OAuth2",
            "testing": "pytest with coverage",
            "deployment": "Docker + Docker Compose"
        },
        "c4_context": "# Context",
        "c4_container": "# Container",
        "c4_component": "# Component",
        "adr_summary": [{"title": "ADR-001", "status": "accepted", "context": "Test", "decision": "Test", "consequences": "Test"}],
        "domain_patterns": ["Test"]
    }"""

    mock_langchain_llm.ainvoke.return_value = mock_response

    result = await project_architect_agent.execute({
        "project_id": "test-123",
        "requirements": sample_requirements,
        "domain": "automotive",
    })

    tech_stack = result["technology_stack"]
    assert "backend" in tech_stack
    assert "database" in tech_stack
    assert "FastAPI" in tech_stack["backend"]
    assert "PostgreSQL" in tech_stack["database"]
