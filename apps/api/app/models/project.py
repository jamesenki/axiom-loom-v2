"""
Project model
"""
from sqlalchemy import Column, String, Text, ForeignKey, DateTime, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.base import Base
import uuid


class Project(Base):
    """Project model - represents an architecture generation project"""

    __tablename__ = "projects"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)

    # Project source
    source_type = Column(String, nullable=False)  # "greenfield" or "github"
    source_url = Column(String, nullable=True)  # GitHub URL if applicable

    # Product brief / requirements
    requirements = Column(Text, nullable=False)

    # Target domain
    domain = Column(String, nullable=False)  # "automotive", "iot", "manufacturing", "universal"

    # Tier classification
    tier = Column(String, nullable=True)  # "bronze", "silver", "gold", "platinum"
    tier_score = Column(JSON, nullable=True)  # Detailed scoring breakdown

    # GitHub repository created for this project
    repository_url = Column(String, nullable=True)

    # Metadata
    metadata = Column(JSON, nullable=True)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Foreign keys
    owner_id = Column(String, ForeignKey("users.id"), nullable=False)

    # Relationships
    owner = relationship("User", back_populates="projects")
    workflows = relationship("Workflow", back_populates="project", cascade="all, delete-orphan")
    artifacts = relationship("Artifact", back_populates="project", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Project {self.name} ({self.id})>"
