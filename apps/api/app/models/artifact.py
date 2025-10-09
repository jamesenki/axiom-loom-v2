"""
Artifact model
"""
from sqlalchemy import Column, String, Text, ForeignKey, DateTime, Enum as SQLEnum, Integer
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.base import Base
import uuid
import enum


class ArtifactType(str, enum.Enum):
    """Types of artifacts generated"""
    # Documentation
    README = "readme"
    API_DOCS = "api_docs"
    ARCHITECTURE_DIAGRAM = "architecture_diagram"
    ADR = "adr"
    RUNBOOK = "runbook"

    # Code
    API_CODE = "api_code"
    DATABASE_SCHEMA = "database_schema"
    TEST_CODE = "test_code"

    # Infrastructure
    DOCKER_COMPOSE = "docker_compose"
    TERRAFORM = "terraform"
    KUBERNETES = "kubernetes"

    # Reports
    QUALITY_REPORT = "quality_report"
    SECURITY_REPORT = "security_report"
    TIER_ASSESSMENT = "tier_assessment"


class Artifact(Base):
    """Artifact model - represents generated files and documentation"""

    __tablename__ = "artifacts"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))

    # Artifact identification
    name = Column(String, nullable=False)
    artifact_type = Column(SQLEnum(ArtifactType), nullable=False, index=True)

    # File information
    file_path = Column(String, nullable=True)  # Relative path in repository
    file_url = Column(String, nullable=True)  # GitHub URL if pushed

    # Content
    content = Column(Text, nullable=True)  # Actual content (for small files)

    # Metadata
    size_bytes = Column(Integer, nullable=True)
    mime_type = Column(String, nullable=True)

    # Agent that created this
    created_by_agent = Column(String, nullable=True)  # "project_architect", "code_generator", etc.

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Foreign keys
    project_id = Column(String, ForeignKey("projects.id"), nullable=False)

    # Relationships
    project = relationship("Project", back_populates="artifacts")

    def __repr__(self):
        return f"<Artifact {self.name} ({self.artifact_type})>"
