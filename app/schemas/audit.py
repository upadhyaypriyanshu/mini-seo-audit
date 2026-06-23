"""Schemas for audit endpoints."""
from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class AuditCreate(BaseModel):
    """Schema for creating a new audit."""
    
    url_id: int


class AuditResponse(BaseModel):
    """Schema for audit response."""
    
    id: int
    url_id: int
    status: str
    title: Optional[str] = None
    meta_description: Optional[str] = None
    h1_count: Optional[int] = None
    word_count: Optional[int] = None
    status_code: Optional[int] = None
    error_message: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class DashboardResponse(BaseModel):
    """Schema for dashboard statistics."""
    
    total_urls: int
    completed: int
    failed: int
    pending: int
    processing: int
    average_word_count: float
