"""Audit model for storing audit results."""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from enum import Enum
from app.database import Base


class AuditStatus(str, Enum):
    """Audit status enum."""
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class Audit(Base):
    """Audit model representing audit results for a URL."""
    
    __tablename__ = "audits"
    
    id = Column(Integer, primary_key=True, index=True)
    url_id = Column(Integer, ForeignKey("urls.id"), index=True, unique=True)
    status = Column(String, default=AuditStatus.PENDING, index=True)
    title = Column(String, nullable=True)
    meta_description = Column(String, nullable=True)
    h1_count = Column(Integer, nullable=True)
    word_count = Column(Integer, nullable=True)
    status_code = Column(Integer, nullable=True)
    error_message = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    url = relationship("URL", back_populates="audits")
