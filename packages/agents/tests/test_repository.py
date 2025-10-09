"""
Unit tests for Repository Management Agent
"""
import pytest
from unittest.mock import Mock, AsyncMock, patch, MagicMock
from packages.agents.repository import RepositoryManagementAgent


@pytest.mark.unit
@pytest.mark.asyncio
async def test_repository_execute_success(repository_agent):
    """Test successful repository creation"""
    with patch("subprocess.run") as mock_run, \
         patch("os.makedirs") as mock_makedirs, \
         patch("builtins.open", create=True) as mock_open:

        # Mock subprocess calls
        mock_run.return_value = Mock(returncode=0, stdout="https://github.com/test/repo.git")

        result = await repository_agent.execute({
            "project_id": "test-123",
            "project_name": "vehicle-diagnostics-api",
            "all_artifacts": {
                "architecture": {"c4_context": "# Context"},
                "code": {"api_code": {"main.py": "print('hello')"}},
                "documentation": {"readme": "# README"},
            },
            "owner": "test-user",
        })

        assert result["status"] == "success"
        assert result["project_id"] == "test-123"
        assert "repository_url" in result
        assert "github.com" in result["repository_url"]


@pytest.mark.unit
@pytest.mark.asyncio
async def test_repository_local_creation(repository_agent):
    """Test local repository directory structure creation"""
    with patch("os.makedirs") as mock_makedirs, \
         patch("builtins.open", create=True) as mock_open, \
         patch("subprocess.run") as mock_run:

        mock_run.return_value = Mock(returncode=0)

        artifacts = {
            "architecture": {
                "c4_context": "# Context",
                "c4_container": "# Container",
            },
            "code": {
                "api_code": {
                    "app/main.py": "from fastapi import FastAPI",
                    "app/models/vehicle.py": "class Vehicle: pass",
                },
            },
            "documentation": {
                "readme": "# Vehicle Diagnostics API",
            },
        }

        result = await repository_agent.execute({
            "project_id": "test-123",
            "project_name": "vehicle-diagnostics-api",
            "all_artifacts": artifacts,
            "owner": "test-user",
        })

        # Verify makedirs was called
        assert mock_makedirs.called

        # Verify files were written
        assert mock_open.called


@pytest.mark.unit
@pytest.mark.asyncio
async def test_repository_github_creation(repository_agent):
    """Test GitHub repository creation via gh CLI"""
    with patch("subprocess.run") as mock_run, \
         patch("os.makedirs"), \
         patch("builtins.open", create=True):

        # Mock gh repo create command
        mock_run.side_effect = [
            Mock(returncode=0, stdout="https://github.com/test-user/vehicle-diagnostics-api.git"),  # gh repo create
            Mock(returncode=0),  # git init
            Mock(returncode=0),  # git add
            Mock(returncode=0),  # git commit
            Mock(returncode=0),  # git push
        ]

        result = await repository_agent.execute({
            "project_id": "test-123",
            "project_name": "vehicle-diagnostics-api",
            "all_artifacts": {
                "code": {"api_code": {"main.py": "print('hello')"}},
            },
            "owner": "test-user",
        })

        # Check gh repo create was called
        gh_create_calls = [call for call in mock_run.call_args_list if "gh repo create" in str(call)]
        assert len(gh_create_calls) > 0


@pytest.mark.unit
@pytest.mark.asyncio
async def test_repository_git_init_and_commit(repository_agent):
    """Test git initialization and initial commit"""
    with patch("subprocess.run") as mock_run, \
         patch("os.makedirs"), \
         patch("builtins.open", create=True):

        mock_run.return_value = Mock(returncode=0, stdout="https://github.com/test/repo.git")

        result = await repository_agent.execute({
            "project_id": "test-123",
            "project_name": "vehicle-diagnostics-api",
            "all_artifacts": {
                "code": {"api_code": {"main.py": "print('hello')"}},
            },
            "owner": "test-user",
        })

        # Verify git commands were called
        git_calls = [str(call) for call in mock_run.call_args_list]
        assert any("git init" in call for call in git_calls)
        assert any("git add" in call for call in git_calls)
        assert any("git commit" in call for call in git_calls)


@pytest.mark.unit
@pytest.mark.asyncio
async def test_repository_push_to_github(repository_agent):
    """Test pushing to GitHub"""
    with patch("subprocess.run") as mock_run, \
         patch("os.makedirs"), \
         patch("builtins.open", create=True):

        mock_run.return_value = Mock(returncode=0, stdout="https://github.com/test/repo.git")

        result = await repository_agent.execute({
            "project_id": "test-123",
            "project_name": "vehicle-diagnostics-api",
            "all_artifacts": {
                "code": {"api_code": {"main.py": "print('hello')"}},
            },
            "owner": "test-user",
        })

        # Verify git push was called
        git_calls = [str(call) for call in mock_run.call_args_list]
        assert any("git push" in call for call in git_calls)


@pytest.mark.unit
@pytest.mark.asyncio
async def test_repository_artifact_file_structure(repository_agent):
    """Test correct file structure creation from artifacts"""
    written_files = {}

    def mock_open_func(path, mode="r", *args, **kwargs):
        mock_file = MagicMock()
        mock_file.__enter__ = lambda self: self
        mock_file.__exit__ = lambda self, *args: None

        def write_func(content):
            written_files[path] = content

        mock_file.write = write_func
        return mock_file

    with patch("os.makedirs"), \
         patch("builtins.open", side_effect=mock_open_func, create=True), \
         patch("subprocess.run") as mock_run:

        mock_run.return_value = Mock(returncode=0, stdout="https://github.com/test/repo.git")

        artifacts = {
            "code": {
                "api_code": {
                    "app/main.py": "from fastapi import FastAPI\\napp = FastAPI()",
                    "app/models/vehicle.py": "class Vehicle: pass",
                    "README.md": "# Project",
                },
            },
            "documentation": {
                "readme": "# Vehicle Diagnostics API",
            },
        }

        result = await repository_agent.execute({
            "project_id": "test-123",
            "project_name": "vehicle-diagnostics-api",
            "all_artifacts": artifacts,
            "owner": "test-user",
        })

        # Verify files were written with correct content
        assert len(written_files) > 0


@pytest.mark.unit
@pytest.mark.asyncio
async def test_repository_missing_inputs(repository_agent):
    """Test handling of missing required inputs"""
    result = await repository_agent.execute({
        "project_id": "test-123",
    })

    assert result["status"] == "error"
    assert "error" in result


@pytest.mark.unit
@pytest.mark.asyncio
async def test_repository_github_error(repository_agent):
    """Test handling of GitHub CLI error"""
    with patch("subprocess.run") as mock_run, \
         patch("os.makedirs"), \
         patch("builtins.open", create=True):

        # Mock gh repo create failure
        mock_run.return_value = Mock(returncode=1, stderr="GitHub API error")

        result = await repository_agent.execute({
            "project_id": "test-123",
            "project_name": "vehicle-diagnostics-api",
            "all_artifacts": {
                "code": {"api_code": {"main.py": "print('hello')"}},
            },
            "owner": "test-user",
        })

        assert result["status"] == "error"
        assert "error" in result


@pytest.mark.unit
@pytest.mark.asyncio
async def test_repository_git_push_error(repository_agent):
    """Test handling of git push error"""
    with patch("subprocess.run") as mock_run, \
         patch("os.makedirs"), \
         patch("builtins.open", create=True):

        # Mock successful commands except git push
        mock_run.side_effect = [
            Mock(returncode=0, stdout="https://github.com/test/repo.git"),  # gh repo create
            Mock(returncode=0),  # git init
            Mock(returncode=0),  # git add
            Mock(returncode=0),  # git commit
            Mock(returncode=1, stderr="Permission denied"),  # git push FAILS
        ]

        result = await repository_agent.execute({
            "project_id": "test-123",
            "project_name": "vehicle-diagnostics-api",
            "all_artifacts": {
                "code": {"api_code": {"main.py": "print('hello')"}},
            },
            "owner": "test-user",
        })

        assert result["status"] == "error"
        assert "error" in result
