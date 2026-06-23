"""Schemas for project endpoints."""
from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class ProjectCreate(BaseModel):
    """Schema for creating a new project."""
    
    name: str


class ProjectUpdate(BaseModel):
    """Schema for updating a project."""
    
    name: Optional[str] = None


class ProjectResponse(BaseModel):
    """Schema for project response."""
    
    id: int
    name: str
    created_at: datetime
    
    class Config:
        from_attributes = True
