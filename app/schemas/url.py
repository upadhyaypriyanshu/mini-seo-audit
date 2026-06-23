"""Schemas for URL endpoints."""
from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class URLCreate(BaseModel):
    """Schema for creating a new URL."""
    
    url: str


class URLUpdate(BaseModel):
    """Schema for updating a URL."""
    
    url: Optional[str] = None


class URLResponse(BaseModel):
    """Schema for URL response."""
    
    id: int
    project_id: int
    url: str
    created_at: datetime
    
    class Config:
        from_attributes = True
