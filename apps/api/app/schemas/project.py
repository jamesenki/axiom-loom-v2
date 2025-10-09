"""
Project schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime


class ProjectCreate(BaseModel):
    """Project creation schema"""

    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    source_type: str = Field(..., description="'greenfield' or 'github'")
    source_url: Optional[str] = Field(None, description="GitHub URL if source_type is 'github'")
    requirements: str = Field(..., description="Product brief / requirements")
    domain: str = Field(..., description="'automotive', 'iot', 'manufacturing', or 'universal'")


class ProjectUpdate(BaseModel):
    """Project update schema"""

    name: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    requirements: Optional[str] = None
    tier: Optional[str] = None
    tier_score: Optional[Dict[str, Any]] = None
    repository_url: Optional[str] = None


class ProjectResponse(BaseModel):
    """Project response schema"""

    id: str
    name: str
    description: Optional[str] = None
    source_type: str
    source_url: Optional[str] = None
    requirements: str
    domain: str
    tier: Optional[str] = None
    tier_score: Optional[Dict[str, Any]] = None
    repository_url: Optional[str] = None
    owner_id: str
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
