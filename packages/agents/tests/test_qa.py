"""
Unit tests for QA Agent
"""
import pytest
from unittest.mock import Mock
from packages.agents.qa import QAAgent


@pytest.mark.unit
@pytest.mark.asyncio
async def test_qa_execute_success(
    qa_agent, sample_architecture, mock_langchain_llm
):
    """Test successful QA assessment"""
    quality_response = Mock()
    quality_response.content = """{
        "code_quality": 85,
        "test_coverage": 80,
        "security": 90,
        "documentation": 88,
        "architecture": 92,
        "issues": ["Missing input validation in endpoint X"],
        "recommendations": ["Add rate limiting", "Implement request logging"]
    }"""

    tier_response = Mock()
    tier_response.content = """{
        "documentation": 88,
        "code_quality": 85,
        "test_coverage": 80,
        "security": 90,
        "architecture": 92,
        "overall": 87,
        "tier": "gold"
    }"""

    mock_langchain_llm.ainvoke.side_effect = [quality_response, tier_response]

    result = await qa_agent.execute({
        "project_id": "test-123",
        "architecture": sample_architecture,
        "code": {"api_code": {}},
        "documentation": {"readme": "# README"},
    })

    assert result["status"] == "success"
    assert result["project_id"] == "test-123"
    assert "quality_report" in result
    assert "tier_assessment" in result
    assert result["tier_assessment"]["tier"] == "gold"
    assert result["tier_assessment"]["overall"] == 87


@pytest.mark.unit
@pytest.mark.asyncio
async def test_qa_platinum_tier(
    qa_agent, sample_architecture, mock_langchain_llm
):
    """Test platinum tier classification (90+)"""
    quality_response = Mock()
    quality_response.content = """{
        "code_quality": 95,
        "test_coverage": 92,
        "security": 95,
        "documentation": 93,
        "architecture": 94,
        "issues": [],
        "recommendations": ["Already excellent quality"]
    }"""

    tier_response = Mock()
    tier_response.content = """{
        "documentation": 93,
        "code_quality": 95,
        "test_coverage": 92,
        "security": 95,
        "architecture": 94,
        "overall": 94,
        "tier": "platinum"
    }"""

    mock_langchain_llm.ainvoke.side_effect = [quality_response, tier_response]

    result = await qa_agent.execute({
        "project_id": "test-123",
        "architecture": sample_architecture,
        "code": {"api_code": {}},
        "documentation": {"readme": "# README"},
    })

    assert result["tier_assessment"]["tier"] == "platinum"
    assert result["tier_assessment"]["overall"] >= 90


@pytest.mark.unit
@pytest.mark.asyncio
async def test_qa_gold_tier(
    qa_agent, sample_architecture, mock_langchain_llm
):
    """Test gold tier classification (80-89)"""
    quality_response = Mock()
    quality_response.content = """{
        "code_quality": 85,
        "test_coverage": 82,
        "security": 88,
        "documentation": 84,
        "architecture": 86,
        "issues": ["Minor code style issues"],
        "recommendations": ["Increase test coverage to 90%"]
    }"""

    tier_response = Mock()
    tier_response.content = """{
        "documentation": 84,
        "code_quality": 85,
        "test_coverage": 82,
        "security": 88,
        "architecture": 86,
        "overall": 85,
        "tier": "gold"
    }"""

    mock_langchain_llm.ainvoke.side_effect = [quality_response, tier_response]

    result = await qa_agent.execute({
        "project_id": "test-123",
        "architecture": sample_architecture,
        "code": {"api_code": {}},
        "documentation": {"readme": "# README"},
    })

    assert result["tier_assessment"]["tier"] == "gold"
    assert 80 <= result["tier_assessment"]["overall"] < 90


@pytest.mark.unit
@pytest.mark.asyncio
async def test_qa_silver_tier(
    qa_agent, sample_architecture, mock_langchain_llm
):
    """Test silver tier classification (70-79)"""
    quality_response = Mock()
    quality_response.content = """{
        "code_quality": 75,
        "test_coverage": 70,
        "security": 78,
        "documentation": 72,
        "architecture": 76,
        "issues": ["Missing error handling", "Incomplete documentation"],
        "recommendations": ["Add comprehensive error handling", "Improve documentation"]
    }"""

    tier_response = Mock()
    tier_response.content = """{
        "documentation": 72,
        "code_quality": 75,
        "test_coverage": 70,
        "security": 78,
        "architecture": 76,
        "overall": 74,
        "tier": "silver"
    }"""

    mock_langchain_llm.ainvoke.side_effect = [quality_response, tier_response]

    result = await qa_agent.execute({
        "project_id": "test-123",
        "architecture": sample_architecture,
        "code": {"api_code": {}},
        "documentation": {"readme": "# README"},
    })

    assert result["tier_assessment"]["tier"] == "silver"
    assert 70 <= result["tier_assessment"]["overall"] < 80


@pytest.mark.unit
@pytest.mark.asyncio
async def test_qa_bronze_tier(
    qa_agent, sample_architecture, mock_langchain_llm
):
    """Test bronze tier classification (<70)"""
    quality_response = Mock()
    quality_response.content = """{
        "code_quality": 60,
        "test_coverage": 50,
        "security": 65,
        "documentation": 55,
        "architecture": 68,
        "issues": ["No tests", "Security vulnerabilities", "Missing documentation"],
        "recommendations": ["Add comprehensive test suite", "Fix security issues", "Write documentation"]
    }"""

    tier_response = Mock()
    tier_response.content = """{
        "documentation": 55,
        "code_quality": 60,
        "test_coverage": 50,
        "security": 65,
        "architecture": 68,
        "overall": 60,
        "tier": "bronze"
    }"""

    mock_langchain_llm.ainvoke.side_effect = [quality_response, tier_response]

    result = await qa_agent.execute({
        "project_id": "test-123",
        "architecture": sample_architecture,
        "code": {"api_code": {}},
        "documentation": {"readme": "# README"},
    })

    assert result["tier_assessment"]["tier"] == "bronze"
    assert result["tier_assessment"]["overall"] < 70


@pytest.mark.unit
@pytest.mark.asyncio
async def test_qa_quality_scores(
    qa_agent, sample_architecture, mock_langchain_llm
):
    """Test quality score breakdown"""
    quality_response = Mock()
    quality_response.content = """{
        "code_quality": 85,
        "test_coverage": 80,
        "security": 90,
        "documentation": 88,
        "architecture": 92,
        "issues": [],
        "recommendations": []
    }"""

    tier_response = Mock()
    tier_response.content = """{
        "documentation": 88,
        "code_quality": 85,
        "test_coverage": 80,
        "security": 90,
        "architecture": 92,
        "overall": 87,
        "tier": "gold"
    }"""

    mock_langchain_llm.ainvoke.side_effect = [quality_response, tier_response]

    result = await qa_agent.execute({
        "project_id": "test-123",
        "architecture": sample_architecture,
        "code": {"api_code": {}},
        "documentation": {"readme": "# README"},
    })

    quality = result["quality_report"]
    assert quality["code_quality"] == 85
    assert quality["test_coverage"] == 80
    assert quality["security"] == 90
    assert quality["documentation"] == 88
    assert quality["architecture"] == 92


@pytest.mark.unit
@pytest.mark.asyncio
async def test_qa_issues_and_recommendations(
    qa_agent, sample_architecture, mock_langchain_llm
):
    """Test issue identification and recommendations"""
    quality_response = Mock()
    quality_response.content = """{
        "code_quality": 75,
        "test_coverage": 70,
        "security": 80,
        "documentation": 75,
        "architecture": 78,
        "issues": [
            "Missing input validation in POST /vehicles endpoint",
            "SQL injection vulnerability in diagnostics query",
            "No rate limiting on public endpoints"
        ],
        "recommendations": [
            "Add Pydantic validation for all request models",
            "Use parameterized queries with SQLAlchemy ORM",
            "Implement rate limiting with Redis",
            "Add API key authentication for public endpoints"
        ]
    }"""

    tier_response = Mock()
    tier_response.content = """{
        "documentation": 75,
        "code_quality": 75,
        "test_coverage": 70,
        "security": 80,
        "architecture": 78,
        "overall": 76,
        "tier": "silver"
    }"""

    mock_langchain_llm.ainvoke.side_effect = [quality_response, tier_response]

    result = await qa_agent.execute({
        "project_id": "test-123",
        "architecture": sample_architecture,
        "code": {"api_code": {}},
        "documentation": {"readme": "# README"},
    })

    quality = result["quality_report"]
    assert len(quality["issues"]) == 3
    assert len(quality["recommendations"]) == 4
    assert any("validation" in issue.lower() for issue in quality["issues"])
    assert any("rate limiting" in rec.lower() for rec in quality["recommendations"])


@pytest.mark.unit
@pytest.mark.asyncio
async def test_qa_missing_inputs(
    qa_agent, mock_langchain_llm
):
    """Test handling of missing required inputs"""
    result = await qa_agent.execute({
        "project_id": "test-123",
    })

    assert result["status"] == "error"
    assert "error" in result


@pytest.mark.unit
@pytest.mark.asyncio
async def test_qa_llm_exception(
    qa_agent, sample_architecture, mock_langchain_llm
):
    """Test handling of LLM API exception"""
    mock_langchain_llm.ainvoke.side_effect = Exception("LLM API error")

    result = await qa_agent.execute({
        "project_id": "test-123",
        "architecture": sample_architecture,
        "code": {"api_code": {}},
        "documentation": {"readme": "# README"},
    })

    assert result["status"] == "error"
    assert "error" in result
