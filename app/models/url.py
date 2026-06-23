"""URL model for storing URLs to be audited."""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class URL(Base):
    """URL model representing a URL to be audited."""
    
    __tablename__ = "urls"
    
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), index=True)
    url = Column(String, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    project = relationship("Project", back_populates="urls")
    audits = relationship("Audit", back_populates="url", cascade="all, delete-orphan")
