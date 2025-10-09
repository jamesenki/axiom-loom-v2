"""
Integration tests for workflow activities
"""
import pytest
from unittest.mock import Mock, AsyncMock, patch
from packages.workflow import activities


@pytest.mark.integration
@pytest.mark.asyncio
async def test_analyze_requirements_activity(sample_requirements):
    """Test analyze_requirements activity integration"""
    with patch("packages.agents.project_architect.ProjectArchitectAgent") as mock_agent_class:
        mock_agent = AsyncMock()
        mock_agent.execute.return_value = {
            "status": "success",
            "project_id": "test-123",
            "domain": "automotive",
            "c4_context": "# Context",
            "c4_container": "# Container",
            "c4_component": "# Component",
            "technology_stack": {"backend": "FastAPI"},
            "adr_summary": [],
            "domain_patterns": [],
        }
        mock_agent_class.return_value = mock_agent

        result = await activities.analyze_requirements(
            project_id="test-123",
            requirements=sample_requirements,
            domain="automotive",
        )

        assert result["status"] == "success"
        assert result["project_id"] == "test-123"
        assert result["domain"] == "automotive"
        mock_agent.execute.assert_called_once()


@pytest.mark.integration
@pytest.mark.asyncio
async def test_generate_code_activity(sample_architecture):
    """Test generate_code activity integration"""
    with patch("packages.agents.code_generator.CodeGeneratorAgent") as mock_agent_class:
        mock_agent = AsyncMock()
        mock_agent.execute.return_value = {
            "status": "success",
            "project_id": "test-123",
            "database_models": [],
            "api_endpoints": [],
            "api_code": {},
        }
        mock_agent_class.return_value = mock_agent

        result = await activities.generate_code(
            project_id="test-123",
            architecture=sample_architecture,
        )

        assert result["status"] == "success"
        assert result["project_id"] == "test-123"
        mock_agent.execute.assert_called_once()


@pytest.mark.integration
@pytest.mark.asyncio
async def test_generate_infrastructure_activity(sample_architecture):
    """Test generate_infrastructure activity integration"""
    with patch("packages.agents.infrastructure.InfrastructureAgent") as mock_agent_class:
        mock_agent = AsyncMock()
        mock_agent.execute.return_value = {
            "status": "success",
            "project_id": "test-123",
            "docker_compose": "version: '3.8'",
            "terraform_templates": {},
        }
        mock_agent_class.return_value = mock_agent

        result = await activities.generate_infrastructure(
            project_id="test-123",
            architecture=sample_architecture,
            code={"api_code": {}},
        )

        assert result["status"] == "success"
        assert result["project_id"] == "test-123"
        assert "docker_compose" in result
        mock_agent.execute.assert_called_once()


@pytest.mark.integration
@pytest.mark.asyncio
async def test_generate_documentation_activity(sample_architecture):
    """Test generate_documentation activity integration"""
    with patch("packages.agents.documentation.DocumentationAgent") as mock_agent_class:
        mock_agent = AsyncMock()
        mock_agent.execute.return_value = {
            "status": "success",
            "project_id": "test-123",
            "readme": "# README",
            "api_docs": "# API Docs",
            "architecture_docs": "# Architecture",
            "runbook": "# Runbook",
        }
        mock_agent_class.return_value = mock_agent

        result = await activities.generate_documentation(
            project_id="test-123",
            architecture=sample_architecture,
            code={"api_code": {}},
            infrastructure={"docker_compose": "version: '3.8'"},
        )

        assert result["status"] == "success"
        assert result["project_id"] == "test-123"
        assert "readme" in result
        mock_agent.execute.assert_called_once()


@pytest.mark.integration
@pytest.mark.asyncio
async def test_assess_quality_activity(sample_architecture):
    """Test assess_quality activity integration"""
    with patch("packages.agents.qa.QAAgent") as mock_agent_class:
        mock_agent = AsyncMock()
        mock_agent.execute.return_value = {
            "status": "success",
            "project_id": "test-123",
            "quality_report": {
                "code_quality": 85,
                "test_coverage": 80,
                "security": 90,
                "documentation": 88,
                "architecture": 92,
            },
            "tier_assessment": {
                "tier": "gold",
                "overall": 87,
            },
        }
        mock_agent_class.return_value = mock_agent

        result = await activities.assess_quality(
            project_id="test-123",
            architecture=sample_architecture,
            code={"api_code": {}},
            documentation={"readme": "# README"},
        )

        assert result["status"] == "success"
        assert result["project_id"] == "test-123"
        assert "quality_report" in result
        assert "tier_assessment" in result
        assert result["tier_assessment"]["tier"] == "gold"
        mock_agent.execute.assert_called_once()


@pytest.mark.integration
@pytest.mark.asyncio
async def test_create_repository_activity(sample_architecture):
    """Test create_repository activity integration"""
    with patch("packages.agents.repository.RepositoryManagementAgent") as mock_agent_class:
        mock_agent = AsyncMock()
        mock_agent.execute.return_value = {
            "status": "success",
            "project_id": "test-123",
            "repository_url": "https://github.com/test-user/test-repo.git",
            "local_path": "/tmp/test-repo",
        }
        mock_agent_class.return_value = mock_agent

        result = await activities.create_repository(
            project_id="test-123",
            project_name="test-repo",
            all_artifacts={
                "architecture": sample_architecture,
                "code": {"api_code": {}},
            },
            owner="test-user",
        )

        assert result["status"] == "success"
        assert result["project_id"] == "test-123"
        assert "repository_url" in result
        assert "github.com" in result["repository_url"]
        mock_agent.execute.assert_called_once()


@pytest.mark.integration
@pytest.mark.asyncio
async def test_activity_error_handling():
    """Test activity error handling"""
    with patch("packages.agents.project_architect.ProjectArchitectAgent") as mock_agent_class:
        mock_agent = AsyncMock()
        mock_agent.execute.side_effect = Exception("Agent execution failed")
        mock_agent_class.return_value = mock_agent

        result = await activities.analyze_requirements(
            project_id="test-123",
            requirements="Build something",
            domain="automotive",
        )

        assert result["status"] == "error"
        assert "error" in result
        assert result["project_id"] == "test-123"


@pytest.mark.integration
@pytest.mark.asyncio
async def test_full_workflow_chain(sample_requirements):
    """Test full workflow activity chain"""
    # Mock all agents
    with patch("packages.agents.project_architect.ProjectArchitectAgent") as mock_pa, \
         patch("packages.agents.code_generator.CodeGeneratorAgent") as mock_cg, \
         patch("packages.agents.infrastructure.InfrastructureAgent") as mock_infra, \
         patch("packages.agents.documentation.DocumentationAgent") as mock_docs, \
         patch("packages.agents.qa.QAAgent") as mock_qa, \
         patch("packages.agents.repository.RepositoryManagementAgent") as mock_repo:

        # Setup mock responses
        architecture_result = {
            "status": "success",
            "project_id": "test-123",
            "domain": "automotive",
            "c4_context": "# Context",
            "c4_container": "# Container",
            "c4_component": "# Component",
            "technology_stack": {"backend": "FastAPI"},
            "adr_summary": [],
            "domain_patterns": [],
        }

        code_result = {
            "status": "success",
            "project_id": "test-123",
            "database_models": [],
            "api_endpoints": [],
            "api_code": {"main.py": "print('hello')"},
        }

        infrastructure_result = {
            "status": "success",
            "project_id": "test-123",
            "docker_compose": "version: '3.8'",
            "terraform_templates": {},
        }

        documentation_result = {
            "status": "success",
            "project_id": "test-123",
            "readme": "# README",
            "api_docs": "# API Docs",
            "architecture_docs": "# Architecture",
            "runbook": "# Runbook",
        }

        quality_result = {
            "status": "success",
            "project_id": "test-123",
            "quality_report": {
                "code_quality": 85,
                "test_coverage": 80,
            },
            "tier_assessment": {"tier": "gold", "overall": 87},
        }

        repository_result = {
            "status": "success",
            "project_id": "test-123",
            "repository_url": "https://github.com/test-user/test-repo.git",
        }

        # Configure mocks
        mock_pa_instance = AsyncMock()
        mock_pa_instance.execute.return_value = architecture_result
        mock_pa.return_value = mock_pa_instance

        mock_cg_instance = AsyncMock()
        mock_cg_instance.execute.return_value = code_result
        mock_cg.return_value = mock_cg_instance

        mock_infra_instance = AsyncMock()
        mock_infra_instance.execute.return_value = infrastructure_result
        mock_infra.return_value = mock_infra_instance

        mock_docs_instance = AsyncMock()
        mock_docs_instance.execute.return_value = documentation_result
        mock_docs.return_value = mock_docs_instance

        mock_qa_instance = AsyncMock()
        mock_qa_instance.execute.return_value = quality_result
        mock_qa.return_value = mock_qa_instance

        mock_repo_instance = AsyncMock()
        mock_repo_instance.execute.return_value = repository_result
        mock_repo.return_value = mock_repo_instance

        # Execute workflow chain
        arch_result = await activities.analyze_requirements("test-123", sample_requirements, "automotive")
        assert arch_result["status"] == "success"

        code_res = await activities.generate_code("test-123", arch_result)
        assert code_res["status"] == "success"

        infra_res = await activities.generate_infrastructure("test-123", arch_result, code_res)
        assert infra_res["status"] == "success"

        docs_res = await activities.generate_documentation("test-123", arch_result, code_res, infra_res)
        assert docs_res["status"] == "success"

        qa_res = await activities.assess_quality("test-123", arch_result, code_res, docs_res)
        assert qa_res["status"] == "success"

        repo_res = await activities.create_repository("test-123", "test-repo", {
            "architecture": arch_result,
            "code": code_res,
            "infrastructure": infra_res,
            "documentation": docs_res,
        }, "test-user")
        assert repo_res["status"] == "success"
        assert "repository_url" in repo_res
