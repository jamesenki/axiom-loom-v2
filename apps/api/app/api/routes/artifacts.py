"""
Artifact management endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.orm import Session
from typing import List
import zipfile
import io
import structlog

from app.db.session import get_db
from app.models.user import User
from app.models.project import Project
from app.models.artifact import Artifact, ArtifactType
from app.api.dependencies import get_current_user

logger = structlog.get_logger()
router = APIRouter()


@router.get("/project/{project_id}")
async def list_project_artifacts(
    project_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    List all artifacts for a project

    Returns artifacts grouped by type.
    """
    # Verify project ownership
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found",
        )

    if project.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have access to this project",
        )

    # Get all artifacts
    artifacts = (
        db.query(Artifact)
        .filter(Artifact.project_id == project_id)
        .order_by(Artifact.created_at.desc())
        .all()
    )

    # Group by type
    grouped = {}
    for artifact in artifacts:
        artifact_type = artifact.artifact_type.value
        if artifact_type not in grouped:
            grouped[artifact_type] = []

        grouped[artifact_type].append({
            "id": artifact.id,
            "name": artifact.name,
            "file_path": artifact.file_path,
            "size_bytes": artifact.size_bytes,
            "created_by_agent": artifact.created_by_agent,
            "created_at": artifact.created_at,
        })

    return {
        "project_id": project_id,
        "total_artifacts": len(artifacts),
        "artifacts_by_type": grouped,
    }


@router.get("/{artifact_id}")
async def get_artifact(
    artifact_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Get a specific artifact with full content
    """
    artifact = db.query(Artifact).filter(Artifact.id == artifact_id).first()

    if not artifact:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Artifact not found",
        )

    # Verify project ownership
    project = db.query(Project).filter(Project.id == artifact.project_id).first()
    if project.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have access to this artifact",
        )

    return {
        "id": artifact.id,
        "name": artifact.name,
        "artifact_type": artifact.artifact_type,
        "file_path": artifact.file_path,
        "content": artifact.content,
        "size_bytes": artifact.size_bytes,
        "mime_type": artifact.mime_type,
        "created_by_agent": artifact.created_by_agent,
        "created_at": artifact.created_at,
        "project_id": artifact.project_id,
    }


@router.get("/project/{project_id}/download")
async def download_project_artifacts(
    project_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Download all project artifacts as a ZIP file
    """
    # Verify project ownership
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found",
        )

    if project.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have access to this project",
        )

    # Get all artifacts
    artifacts = (
        db.query(Artifact)
        .filter(Artifact.project_id == project_id)
        .all()
    )

    if not artifacts:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No artifacts found for this project",
        )

    # Create ZIP file in memory
    zip_buffer = io.BytesIO()

    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
        for artifact in artifacts:
            if artifact.content and artifact.file_path:
                zip_file.writestr(artifact.file_path, artifact.content)

    zip_buffer.seek(0)

    logger.info(
        "Artifacts downloaded",
        project_id=project_id,
        artifact_count=len(artifacts),
        user_id=current_user.id,
    )

    return Response(
        content=zip_buffer.getvalue(),
        media_type="application/zip",
        headers={
            "Content-Disposition": f"attachment; filename={project.name}-artifacts.zip"
        },
    )


@router.delete("/{artifact_id}")
async def delete_artifact(
    artifact_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete an artifact"""
    artifact = db.query(Artifact).filter(Artifact.id == artifact_id).first()

    if not artifact:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Artifact not found",
        )

    # Verify project ownership
    project = db.query(Project).filter(Project.id == artifact.project_id).first()
    if project.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have access to this artifact",
        )

    db.delete(artifact)
    db.commit()

    logger.info("Artifact deleted", artifact_id=artifact_id, user_id=current_user.id)

    return {"message": "Artifact deleted successfully"}
