"""
Artifact storage utilities

Helper functions to save workflow artifacts to the database.
"""
from sqlalchemy.orm import Session
from app.models.artifact import Artifact, ArtifactType
import structlog

logger = structlog.get_logger()


def save_artifact(
    db: Session,
    project_id: str,
    artifact_type: ArtifactType,
    name: str,
    content: str,
    created_by_agent: str,
    file_path: str = None,
) -> Artifact:
    """
    Save an artifact to the database

    Args:
        db: Database session
        project_id: Project UUID
        artifact_type: Type of artifact
        name: Artifact name
        content: Artifact content
        created_by_agent: Name of agent that created this
        file_path: Optional file path in repository

    Returns:
        Artifact model instance
    """
    artifact = Artifact(
        project_id=project_id,
        artifact_type=artifact_type,
        name=name,
        content=content,
        created_by_agent=created_by_agent,
        file_path=file_path,
        size_bytes=len(content.encode("utf-8")) if content else 0,
        mime_type="text/plain",  # TODO: Detect mime type
    )

    db.add(artifact)
    db.commit()
    db.refresh(artifact)

    logger.info(
        "Artifact saved",
        artifact_id=artifact.id,
        project_id=project_id,
        type=artifact_type,
        name=name,
    )

    return artifact


def save_architecture_artifacts(
    db: Session, project_id: str, architecture_result: dict
) -> list[Artifact]:
    """Save all architecture artifacts from Project Architect Agent"""

    artifacts = []

    # Save C4 diagrams
    if architecture_result.get("c4_context"):
        artifacts.append(
            save_artifact(
                db,
                project_id,
                ArtifactType.ARCHITECTURE_DIAGRAM,
                "C4 Context Diagram",
                architecture_result["c4_context"],
                "project_architect",
                "docs/architecture/c4-context.puml",
            )
        )

    if architecture_result.get("c4_container"):
        artifacts.append(
            save_artifact(
                db,
                project_id,
                ArtifactType.ARCHITECTURE_DIAGRAM,
                "C4 Container Diagram",
                architecture_result["c4_container"],
                "project_architect",
                "docs/architecture/c4-container.puml",
            )
        )

    # Save ADRs
    adrs = architecture_result.get("adrs", [])
    for i, adr in enumerate(adrs, 1):
        adr_content = f"""# {adr.get('title', f'ADR-{i:03d}')}

## Status
{adr.get('status', 'Accepted')}

## Context
{adr.get('context', '')}

## Decision
{adr.get('decision', '')}

## Consequences
{adr.get('consequences', '')}
"""
        artifacts.append(
            save_artifact(
                db,
                project_id,
                ArtifactType.ADR,
                f"ADR-{i:03d}: {adr.get('title', 'Decision')}",
                adr_content,
                "project_architect",
                f"docs/architecture/adr/{i:03d}-{adr.get('title', 'decision').lower().replace(' ', '-')}.md",
            )
        )

    return artifacts


def save_code_artifacts(
    db: Session, project_id: str, code_result: dict
) -> list[Artifact]:
    """Save all code artifacts from Code Generator Agent"""

    artifacts = []

    # Save API code files
    api_code = code_result.get("api_code", {})
    for file_path, content in api_code.items():
        artifacts.append(
            save_artifact(
                db,
                project_id,
                ArtifactType.API_CODE,
                f"API: {file_path}",
                content,
                "code_generator",
                file_path,
            )
        )

    # Save database schema
    if code_result.get("models"):
        import json

        schema_content = json.dumps(code_result["models"], indent=2)
        artifacts.append(
            save_artifact(
                db,
                project_id,
                ArtifactType.DATABASE_SCHEMA,
                "Database Schema",
                schema_content,
                "code_generator",
                "docs/database-schema.json",
            )
        )

    # Save test files
    unit_tests = code_result.get("unit_tests", {})
    for file_path, content in unit_tests.items():
        artifacts.append(
            save_artifact(
                db,
                project_id,
                ArtifactType.TEST_CODE,
                f"Test: {file_path}",
                content,
                "code_generator",
                file_path,
            )
        )

    integration_tests = code_result.get("integration_tests", {})
    for file_path, content in integration_tests.items():
        artifacts.append(
            save_artifact(
                db,
                project_id,
                ArtifactType.TEST_CODE,
                f"Integration Test: {file_path}",
                content,
                "code_generator",
                file_path,
            )
        )

    return artifacts


def save_infrastructure_artifacts(
    db: Session, project_id: str, infra_result: dict
) -> list[Artifact]:
    """Save all infrastructure artifacts from Infrastructure Agent"""

    artifacts = []

    # Save docker-compose.yml
    if infra_result.get("docker_compose"):
        artifacts.append(
            save_artifact(
                db,
                project_id,
                ArtifactType.DOCKER_COMPOSE,
                "docker-compose.yml",
                infra_result["docker_compose"],
                "infrastructure",
                "docker-compose.yml",
            )
        )

    # Save Dockerfile
    if infra_result.get("dockerfile"):
        artifacts.append(
            save_artifact(
                db,
                project_id,
                ArtifactType.DOCKER_COMPOSE,
                "Dockerfile",
                infra_result["dockerfile"],
                "infrastructure",
                "Dockerfile",
            )
        )

    # Save Terraform files
    terraform = infra_result.get("terraform", {})
    for file_path, content in terraform.items():
        artifacts.append(
            save_artifact(
                db,
                project_id,
                ArtifactType.TERRAFORM,
                f"Terraform: {file_path}",
                content,
                "infrastructure",
                f"terraform/{file_path}",
            )
        )

    return artifacts


def save_documentation_artifacts(
    db: Session, project_id: str, docs_result: dict
) -> list[Artifact]:
    """Save all documentation artifacts from Documentation Agent"""

    artifacts = []

    # Save README
    if docs_result.get("readme"):
        artifacts.append(
            save_artifact(
                db,
                project_id,
                ArtifactType.README,
                "README.md",
                docs_result["readme"],
                "documentation",
                "README.md",
            )
        )

    # Save API documentation
    if docs_result.get("api_docs"):
        artifacts.append(
            save_artifact(
                db,
                project_id,
                ArtifactType.API_DOCS,
                "API Documentation",
                docs_result["api_docs"],
                "documentation",
                "docs/api-spec.yaml",
            )
        )

    # Save runbook
    if docs_result.get("runbook"):
        artifacts.append(
            save_artifact(
                db,
                project_id,
                ArtifactType.RUNBOOK,
                "Deployment Runbook",
                docs_result["runbook"],
                "documentation",
                "RUNBOOK.md",
            )
        )

    # Save developer guide
    if docs_result.get("developer_guide"):
        artifacts.append(
            save_artifact(
                db,
                project_id,
                ArtifactType.RUNBOOK,
                "Developer Guide",
                docs_result["developer_guide"],
                "documentation",
                "DEVELOPER_GUIDE.md",
            )
        )

    # Save architecture docs
    if docs_result.get("architecture_docs"):
        artifacts.append(
            save_artifact(
                db,
                project_id,
                ArtifactType.ARCHITECTURE_DIAGRAM,
                "Architecture Documentation",
                docs_result["architecture_docs"],
                "documentation",
                "ARCHITECTURE.md",
            )
        )

    return artifacts


def save_qa_artifacts(
    db: Session, project_id: str, qa_result: dict
) -> list[Artifact]:
    """Save QA assessment artifacts"""

    artifacts = []

    # Save tier assessment
    import json

    assessment_content = json.dumps(
        {
            "tier": qa_result.get("tier"),
            "score": qa_result.get("score"),
            "issues": qa_result.get("issues", []),
            "recommendations": qa_result.get("recommendations", []),
        },
        indent=2,
    )

    artifacts.append(
        save_artifact(
            db,
            project_id,
            ArtifactType.TIER_ASSESSMENT,
            "Quality Assessment",
            assessment_content,
            "qa",
            "docs/quality-assessment.json",
        )
    )

    # Save security report if issues found
    issues = qa_result.get("issues", [])
    if issues:
        security_issues = [i for i in issues if i.get("category") == "security"]
        if security_issues:
            report_content = json.dumps(security_issues, indent=2)
            artifacts.append(
                save_artifact(
                    db,
                    project_id,
                    ArtifactType.SECURITY_REPORT,
                    "Security Report",
                    report_content,
                    "qa",
                    "docs/security-report.json",
                )
            )

    return artifacts
