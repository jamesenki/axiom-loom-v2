"""
Workflow management endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from temporalio.client import WorkflowHandle
import structlog

from app.db.session import get_db
from app.models.user import User
from app.models.workflow import Workflow, WorkflowStatus
from app.models.project import Project
from app.api.dependencies import get_current_user
from packages.workflow.client import get_temporal_client
from packages.workflow.workflows import ArchitectureGenerationWorkflow

logger = structlog.get_logger()
router = APIRouter()

# Task queue name
TASK_QUEUE = "architecture-generation"


@router.post("/start/{project_id}", status_code=status.HTTP_202_ACCEPTED)
async def start_workflow(
    project_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Start architecture generation workflow for a project

    This starts a Temporal workflow that orchestrates the 6 AI agents
    to generate a complete architecture package.

    Returns workflow ID for status tracking.
    """
    # Get project
    project = db.query(Project).filter(Project.id == project_id).first()

    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found",
        )

    # Check ownership
    if project.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have access to this project",
        )

    # Check if workflow already running
    existing_workflow = (
        db.query(Workflow)
        .filter(
            Workflow.project_id == project_id,
            Workflow.status.in_([WorkflowStatus.PENDING, WorkflowStatus.RUNNING]),
        )
        .first()
    )

    if existing_workflow:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Workflow already running for this project: {existing_workflow.id}",
        )

    # Connect to Temporal
    temporal_client = await get_temporal_client()

    # Start workflow
    workflow_id = f"architecture-gen-{project_id}"

    try:
        handle: WorkflowHandle = await temporal_client.start_workflow(
            ArchitectureGenerationWorkflow.run,
            args=[project_id, project.requirements, project.domain],
            id=workflow_id,
            task_queue=TASK_QUEUE,
        )

        # Create workflow record in database
        new_workflow = Workflow(
            temporal_workflow_id=workflow_id,
            temporal_run_id=handle.first_execution_run_id,
            workflow_type="architecture_generation",
            status=WorkflowStatus.RUNNING,
            project_id=project_id,
            input_data={
                "requirements": project.requirements,
                "domain": project.domain,
            },
        )

        db.add(new_workflow)
        db.commit()
        db.refresh(new_workflow)

        logger.info(
            "Workflow started",
            workflow_id=new_workflow.id,
            temporal_workflow_id=workflow_id,
            project_id=project_id,
        )

        return {
            "workflow_id": new_workflow.id,
            "temporal_workflow_id": workflow_id,
            "status": "running",
            "project_id": project_id,
        }

    except Exception as e:
        logger.error("Failed to start workflow", error=str(e), project_id=project_id)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to start workflow: {str(e)}",
        )


@router.get("/{workflow_id}")
async def get_workflow_status(
    workflow_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Get workflow execution status

    Returns current phase, progress percentage, and status.
    """
    workflow = db.query(Workflow).filter(Workflow.id == workflow_id).first()

    if not workflow:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow not found",
        )

    # Check project ownership
    project = db.query(Project).filter(Project.id == workflow.project_id).first()
    if project.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have access to this workflow",
        )

    # Query Temporal for live status
    try:
        temporal_client = await get_temporal_client()
        handle = temporal_client.get_workflow_handle(workflow.temporal_workflow_id)

        # Query workflow status
        status_result = await handle.query(ArchitectureGenerationWorkflow.get_status)

        # Update database
        workflow.current_phase = status_result.get("current_phase")
        workflow.progress_percentage = str(status_result.get("progress", 0))
        db.commit()

    except Exception as e:
        logger.warning("Failed to query Temporal", error=str(e), workflow_id=workflow_id)

    return {
        "workflow_id": workflow.id,
        "temporal_workflow_id": workflow.temporal_workflow_id,
        "status": workflow.status,
        "current_phase": workflow.current_phase,
        "progress_percentage": workflow.progress_percentage,
        "project_id": workflow.project_id,
        "created_at": workflow.created_at,
    }


@router.get("/{workflow_id}/logs")
async def get_workflow_logs(workflow_id: str):
    """Get workflow execution logs"""
    # TODO: Implement workflow logs retrieval from Temporal
    return {
        "message": "Workflow logs endpoint - to be implemented",
        "workflow_id": workflow_id,
    }


@router.post("/{workflow_id}/cancel")
async def cancel_workflow(
    workflow_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Cancel a running workflow

    Sends cancellation signal to Temporal workflow.
    """
    workflow = db.query(Workflow).filter(Workflow.id == workflow_id).first()

    if not workflow:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow not found",
        )

    # Check project ownership
    project = db.query(Project).filter(Project.id == workflow.project_id).first()
    if project.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have access to this workflow",
        )

    if workflow.status not in [WorkflowStatus.PENDING, WorkflowStatus.RUNNING]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot cancel workflow in {workflow.status} state",
        )

    # Cancel in Temporal
    try:
        temporal_client = await get_temporal_client()
        handle = temporal_client.get_workflow_handle(workflow.temporal_workflow_id)
        await handle.cancel()

        # Update database
        workflow.status = WorkflowStatus.CANCELLED
        db.commit()

        logger.info("Workflow cancelled", workflow_id=workflow_id)

        return {
            "workflow_id": workflow_id,
            "status": "cancelled",
        }

    except Exception as e:
        logger.error("Failed to cancel workflow", error=str(e), workflow_id=workflow_id)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to cancel workflow: {str(e)}",
        )
