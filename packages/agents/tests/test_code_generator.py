"""
Unit tests for Code Generator Agent
"""
import pytest
from unittest.mock import Mock, AsyncMock
from packages.agents.code_generator import CodeGeneratorAgent


@pytest.mark.unit
@pytest.mark.asyncio
async def test_code_generator_execute_success(
    code_generator_agent, sample_architecture, mock_langchain_llm
):
    """Test successful code generation"""
    # Mock database models response
    models_response = Mock()
    models_response.content = """[
        {
            "name": "Vehicle",
            "fields": [
                {"name": "id", "type": "UUID", "primary_key": true},
                {"name": "vin", "type": "String", "unique": true, "nullable": false}
            ],
            "relationships": []
        }
    ]"""

    # Mock API endpoints response
    endpoints_response = Mock()
    endpoints_response.content = """[
        {
            "path": "/api/v1/vehicles",
            "method": "POST",
            "summary": "Create vehicle",
            "request_model": "VehicleCreate",
            "response_model": "Vehicle"
        }
    ]"""

    # Mock API code response
    code_response = Mock()
    code_response.content = """{
        "models/vehicle.py": "from sqlalchemy import Column, String\\nclass Vehicle(Base):\\n    __tablename__ = 'vehicles'",
        "api/routes/vehicles.py": "@router.post('/vehicles')\\nasync def create_vehicle():\\n    pass",
        "schemas/vehicle.py": "class VehicleCreate(BaseModel):\\n    vin: str",
        "tests/test_vehicles.py": "def test_create_vehicle():\\n    assert True"
    }"""

    mock_langchain_llm.ainvoke.side_effect = [
        models_response,
        endpoints_response,
        code_response,
    ]

    result = await code_generator_agent.execute({
        "project_id": "test-123",
        "architecture": sample_architecture,
    })

    assert result["status"] == "success"
    assert result["project_id"] == "test-123"
    assert "database_models" in result
    assert "api_endpoints" in result
    assert "api_code" in result
    assert len(result["database_models"]) > 0
    assert len(result["api_endpoints"]) > 0
    assert len(result["api_code"]) > 0


@pytest.mark.unit
@pytest.mark.asyncio
async def test_code_generator_database_models(
    code_generator_agent, sample_architecture, mock_langchain_llm
):
    """Test database model generation"""
    models_response = Mock()
    models_response.content = """[
        {
            "name": "Vehicle",
            "fields": [
                {"name": "id", "type": "UUID", "primary_key": true},
                {"name": "vin", "type": "String", "unique": true, "nullable": false},
                {"name": "make", "type": "String", "nullable": false},
                {"name": "model", "type": "String", "nullable": false},
                {"name": "year", "type": "Integer", "nullable": false}
            ],
            "relationships": [
                {"name": "diagnostics", "target": "DiagnosticSession", "relationship_type": "one_to_many"}
            ]
        },
        {
            "name": "DiagnosticSession",
            "fields": [
                {"name": "id", "type": "UUID", "primary_key": true},
                {"name": "vehicle_id", "type": "UUID", "foreign_key": "vehicles.id", "nullable": false},
                {"name": "diagnostic_codes", "type": "JSONB", "nullable": false}
            ],
            "relationships": []
        }
    ]"""

    endpoints_response = Mock()
    endpoints_response.content = "[]"

    code_response = Mock()
    code_response.content = "{}"

    mock_langchain_llm.ainvoke.side_effect = [
        models_response,
        endpoints_response,
        code_response,
    ]

    result = await code_generator_agent.execute({
        "project_id": "test-123",
        "architecture": sample_architecture,
    })

    models = result["database_models"]
    assert len(models) == 2

    vehicle_model = next(m for m in models if m["name"] == "Vehicle")
    assert vehicle_model["name"] == "Vehicle"
    assert len(vehicle_model["fields"]) == 5
    assert any(f["name"] == "vin" and f.get("unique") for f in vehicle_model["fields"])
    assert len(vehicle_model["relationships"]) == 1


@pytest.mark.unit
@pytest.mark.asyncio
async def test_code_generator_api_endpoints(
    code_generator_agent, sample_architecture, mock_langchain_llm
):
    """Test API endpoint generation"""
    models_response = Mock()
    models_response.content = "[]"

    endpoints_response = Mock()
    endpoints_response.content = """[
        {
            "path": "/api/v1/vehicles",
            "method": "POST",
            "summary": "Create vehicle",
            "request_model": "VehicleCreate",
            "response_model": "Vehicle",
            "requires_auth": true
        },
        {
            "path": "/api/v1/vehicles/{vehicle_id}",
            "method": "GET",
            "summary": "Get vehicle by ID",
            "response_model": "Vehicle",
            "requires_auth": true
        },
        {
            "path": "/api/v1/vehicles/{vehicle_id}/diagnostics",
            "method": "GET",
            "summary": "Get vehicle diagnostics",
            "response_model": "List[DiagnosticSession]",
            "requires_auth": true
        }
    ]"""

    code_response = Mock()
    code_response.content = "{}"

    mock_langchain_llm.ainvoke.side_effect = [
        models_response,
        endpoints_response,
        code_response,
    ]

    result = await code_generator_agent.execute({
        "project_id": "test-123",
        "architecture": sample_architecture,
    })

    endpoints = result["api_endpoints"]
    assert len(endpoints) == 3

    create_endpoint = next(e for e in endpoints if e["method"] == "POST")
    assert create_endpoint["path"] == "/api/v1/vehicles"
    assert create_endpoint["request_model"] == "VehicleCreate"
    assert create_endpoint["response_model"] == "Vehicle"
    assert create_endpoint.get("requires_auth") is True


@pytest.mark.unit
@pytest.mark.asyncio
async def test_code_generator_api_code_files(
    code_generator_agent, sample_architecture, mock_langchain_llm
):
    """Test API code file generation"""
    models_response = Mock()
    models_response.content = "[]"

    endpoints_response = Mock()
    endpoints_response.content = "[]"

    code_response = Mock()
    code_response.content = """{
        "app/models/vehicle.py": "from sqlalchemy import Column, String, Integer\\nfrom sqlalchemy.dialects.postgresql import UUID\\nfrom app.db.base import Base\\n\\nclass Vehicle(Base):\\n    __tablename__ = 'vehicles'\\n    id = Column(UUID, primary_key=True)\\n    vin = Column(String, unique=True, nullable=False)",
        "app/api/routes/vehicles.py": "from fastapi import APIRouter, Depends\\nfrom app.schemas.vehicle import VehicleCreate, Vehicle\\n\\nrouter = APIRouter()\\n\\n@router.post('/vehicles', response_model=Vehicle)\\nasync def create_vehicle(vehicle: VehicleCreate):\\n    pass",
        "app/schemas/vehicle.py": "from pydantic import BaseModel\\n\\nclass VehicleCreate(BaseModel):\\n    vin: str\\n    make: str\\n    model: str\\n    year: int\\n\\nclass Vehicle(VehicleCreate):\\n    id: str",
        "app/tests/test_vehicles.py": "import pytest\\nfrom fastapi.testclient import TestClient\\n\\ndef test_create_vehicle(client: TestClient):\\n    response = client.post('/api/v1/vehicles', json={'vin': 'TEST123'})\\n    assert response.status_code == 200"
    }"""

    mock_langchain_llm.ainvoke.side_effect = [
        models_response,
        endpoints_response,
        code_response,
    ]

    result = await code_generator_agent.execute({
        "project_id": "test-123",
        "architecture": sample_architecture,
    })

    code_files = result["api_code"]
    assert len(code_files) == 4
    assert "app/models/vehicle.py" in code_files
    assert "app/api/routes/vehicles.py" in code_files
    assert "app/schemas/vehicle.py" in code_files
    assert "app/tests/test_vehicles.py" in code_files

    # Check model file contains SQLAlchemy code
    assert "class Vehicle(Base)" in code_files["app/models/vehicle.py"]
    assert "Column" in code_files["app/models/vehicle.py"]

    # Check route file contains FastAPI code
    assert "@router.post" in code_files["app/api/routes/vehicles.py"]
    assert "async def" in code_files["app/api/routes/vehicles.py"]


@pytest.mark.unit
@pytest.mark.asyncio
async def test_code_generator_missing_architecture(
    code_generator_agent, mock_langchain_llm
):
    """Test handling of missing architecture input"""
    result = await code_generator_agent.execute({
        "project_id": "test-123",
    })

    assert result["status"] == "error"
    assert "error" in result


@pytest.mark.unit
@pytest.mark.asyncio
async def test_code_generator_llm_exception(
    code_generator_agent, sample_architecture, mock_langchain_llm
):
    """Test handling of LLM API exception"""
    mock_langchain_llm.ainvoke.side_effect = Exception("LLM API error")

    result = await code_generator_agent.execute({
        "project_id": "test-123",
        "architecture": sample_architecture,
    })

    assert result["status"] == "error"
    assert "error" in result


@pytest.mark.unit
@pytest.mark.asyncio
async def test_code_generator_invalid_json_response(
    code_generator_agent, sample_architecture, mock_langchain_llm
):
    """Test handling of invalid JSON response"""
    invalid_response = Mock()
    invalid_response.content = "Not valid JSON"

    mock_langchain_llm.ainvoke.return_value = invalid_response

    result = await code_generator_agent.execute({
        "project_id": "test-123",
        "architecture": sample_architecture,
    })

    assert result["status"] == "error"
    assert "error" in result


@pytest.mark.unit
@pytest.mark.asyncio
async def test_code_generator_with_tests(
    code_generator_agent, sample_architecture, mock_langchain_llm
):
    """Test that generated code includes test files"""
    models_response = Mock()
    models_response.content = "[]"

    endpoints_response = Mock()
    endpoints_response.content = "[]"

    code_response = Mock()
    code_response.content = """{
        "app/tests/test_vehicles.py": "import pytest\\n\\ndef test_create_vehicle():\\n    assert True",
        "app/tests/test_diagnostics.py": "import pytest\\n\\ndef test_diagnostics():\\n    assert True",
        "app/tests/conftest.py": "import pytest\\nfrom fastapi.testclient import TestClient\\n\\n@pytest.fixture\\ndef client():\\n    return TestClient(app)"
    }"""

    mock_langchain_llm.ainvoke.side_effect = [
        models_response,
        endpoints_response,
        code_response,
    ]

    result = await code_generator_agent.execute({
        "project_id": "test-123",
        "architecture": sample_architecture,
    })

    code_files = result["api_code"]
    test_files = [f for f in code_files.keys() if "test" in f]
    assert len(test_files) >= 2
    assert any("conftest" in f for f in test_files)
