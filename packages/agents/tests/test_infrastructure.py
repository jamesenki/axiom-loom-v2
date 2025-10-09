"""
Unit tests for Infrastructure Agent
"""
import pytest
from unittest.mock import Mock
from packages.agents.infrastructure import InfrastructureAgent


@pytest.mark.unit
@pytest.mark.asyncio
async def test_infrastructure_execute_success(
    infrastructure_agent, sample_architecture, mock_langchain_llm
):
    """Test successful infrastructure generation"""
    compose_response = Mock()
    compose_response.content = """version: '3.8'
services:
  api:
    build: .
    ports:
      - "8000:8000"
  db:
    image: postgres:15
    environment:
      POSTGRES_DB: vehicledb"""

    terraform_response = Mock()
    terraform_response.content = """{
        "main.tf": "terraform {\\n  required_version = \\">= 1.0\\\"\\n}",
        "variables.tf": "variable \\"region\\" {\\n  type = string\\n}",
        "outputs.tf": "output \\"api_url\\" {\\n  value = \\"example.com\\"\\n}"
    }"""

    mock_langchain_llm.ainvoke.side_effect = [compose_response, terraform_response]

    result = await infrastructure_agent.execute({
        "project_id": "test-123",
        "architecture": sample_architecture,
        "code": {"api_code": {}},
    })

    assert result["status"] == "success"
    assert result["project_id"] == "test-123"
    assert "docker_compose" in result
    assert "terraform_templates" in result
    assert "version: '3.8'" in result["docker_compose"]
    assert len(result["terraform_templates"]) > 0


@pytest.mark.unit
@pytest.mark.asyncio
async def test_infrastructure_docker_compose_generation(
    infrastructure_agent, sample_architecture, mock_langchain_llm
):
    """Test Docker Compose generation with multiple services"""
    compose_response = Mock()
    compose_response.content = """version: '3.8'

services:
  api:
    build:
      context: .
      dockerfile: Dockerfile
    ports:
      - "8000:8000"
    environment:
      DATABASE_URL: postgresql://user:pass@db:5432/vehicledb
      REDIS_URL: redis://redis:6379
    depends_on:
      - db
      - redis

  db:
    image: postgres:15
    environment:
      POSTGRES_DB: vehicledb
      POSTGRES_USER: user
      POSTGRES_PASSWORD: pass
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

volumes:
  postgres_data:"""

    terraform_response = Mock()
    terraform_response.content = "{}"

    mock_langchain_llm.ainvoke.side_effect = [compose_response, terraform_response]

    result = await infrastructure_agent.execute({
        "project_id": "test-123",
        "architecture": sample_architecture,
        "code": {"api_code": {}},
    })

    compose = result["docker_compose"]
    assert "version: '3.8'" in compose
    assert "services:" in compose
    assert "api:" in compose
    assert "db:" in compose
    assert "redis:" in compose
    assert "postgres:15" in compose
    assert "redis:7" in compose
    assert "volumes:" in compose


@pytest.mark.unit
@pytest.mark.asyncio
async def test_infrastructure_terraform_templates(
    infrastructure_agent, sample_architecture, mock_langchain_llm
):
    """Test Terraform template generation"""
    compose_response = Mock()
    compose_response.content = "version: '3.8'"

    terraform_response = Mock()
    terraform_response.content = """{
        "main.tf": "terraform {\\n  required_version = \\">= 1.0\\"\\n  required_providers {\\n    aws = {\\n      source = \\"hashicorp/aws\\"\\n      version = \\"~> 5.0\\"\\n    }\\n  }\\n}\\n\\nprovider \\"aws\\" {\\n  region = var.region\\n}",
        "variables.tf": "variable \\"region\\" {\\n  description = \\"AWS region\\"\\n  type = string\\n  default = \\"us-east-1\\"\\n}\\n\\nvariable \\"environment\\" {\\n  description = \\"Environment name\\"\\n  type = string\\n}",
        "vpc.tf": "resource \\"aws_vpc\\" \\"main\\" {\\n  cidr_block = \\"10.0.0.0/16\\"\\n  tags = {\\n    Name = \\"vehicle-diagnostics-vpc\\"\\n  }\\n}",
        "ecs.tf": "resource \\"aws_ecs_cluster\\" \\"main\\" {\\n  name = \\"vehicle-diagnostics-cluster\\"\\n}",
        "outputs.tf": "output \\"vpc_id\\" {\\n  value = aws_vpc.main.id\\n}\\n\\noutput \\"api_url\\" {\\n  value = \\"https://api.example.com\\"\\n}"
    }"""

    mock_langchain_llm.ainvoke.side_effect = [compose_response, terraform_response]

    result = await infrastructure_agent.execute({
        "project_id": "test-123",
        "architecture": sample_architecture,
        "code": {"api_code": {}},
    })

    terraform = result["terraform_templates"]
    assert "main.tf" in terraform
    assert "variables.tf" in terraform
    assert "outputs.tf" in terraform
    assert "terraform {" in terraform["main.tf"]
    assert "variable" in terraform["variables.tf"]
    assert "output" in terraform["outputs.tf"]


@pytest.mark.unit
@pytest.mark.asyncio
async def test_infrastructure_with_database(
    infrastructure_agent, sample_architecture, mock_langchain_llm
):
    """Test infrastructure generation includes database configuration"""
    compose_response = Mock()
    compose_response.content = """version: '3.8'
services:
  db:
    image: postgres:15
    environment:
      POSTGRES_DB: vehicledb
      POSTGRES_USER: admin
      POSTGRES_PASSWORD: secretpass
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./init.sql:/docker-entrypoint-initdb.d/init.sql
volumes:
  postgres_data:"""

    terraform_response = Mock()
    terraform_response.content = "{}"

    mock_langchain_llm.ainvoke.side_effect = [compose_response, terraform_response]

    result = await infrastructure_agent.execute({
        "project_id": "test-123",
        "architecture": sample_architecture,
        "code": {"api_code": {}},
    })

    compose = result["docker_compose"]
    assert "postgres:15" in compose
    assert "POSTGRES_DB" in compose
    assert "postgres_data" in compose


@pytest.mark.unit
@pytest.mark.asyncio
async def test_infrastructure_missing_inputs(
    infrastructure_agent, mock_langchain_llm
):
    """Test handling of missing required inputs"""
    result = await infrastructure_agent.execute({
        "project_id": "test-123",
    })

    assert result["status"] == "error"
    assert "error" in result


@pytest.mark.unit
@pytest.mark.asyncio
async def test_infrastructure_llm_exception(
    infrastructure_agent, sample_architecture, mock_langchain_llm
):
    """Test handling of LLM API exception"""
    mock_langchain_llm.ainvoke.side_effect = Exception("LLM API error")

    result = await infrastructure_agent.execute({
        "project_id": "test-123",
        "architecture": sample_architecture,
        "code": {"api_code": {}},
    })

    assert result["status"] == "error"
    assert "error" in result
