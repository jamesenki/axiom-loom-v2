"""
Workflow model
"""
from sqlalchemy import Column, String, Text, ForeignKey, DateTime, Enum as SQLEnum, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.base import Base
import uuid
import enum


class WorkflowStatus(str, enum.Enum):
    """Workflow execution status"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class Workflow(Base):
    """Workflow model - represents a Temporal workflow execution"""

    __tablename__ = "workflows"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))

    # Temporal workflow ID
    temporal_workflow_id = Column(String, unique=True, nullable=False, index=True)
    temporal_run_id = Column(String, nullable=True)

    # Workflow type
    workflow_type = Column(String, nullable=False)  # "architecture_generation", "code_generation", etc.

    # Status
    status = Column(SQLEnum(WorkflowStatus), default=WorkflowStatus.PENDING, nullable=False, index=True)

    # Progress tracking
    current_phase = Column(String, nullable=True)  # Current agent/phase executing
    progress_percentage = Column(String, nullable=True)  # "25", "50", "75", "100"

    # Error information
    error_message = Column(Text, nullable=True)
    error_trace = Column(Text, nullable=True)

    # Input/Output
    input_data = Column(JSON, nullable=True)
    output_data = Column(JSON, nullable=True)

    # Metadata
    metadata = Column(JSON, nullable=True)

    # Timestamps
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Foreign keys
    project_id = Column(String, ForeignKey("projects.id"), nullable=False)

    # Relationships
    project = relationship("Project", back_populates="workflows")

    def __repr__(self):
        return f"<Workflow {self.temporal_workflow_id} ({self.status})>"
