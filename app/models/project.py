"""Project model for storing SEO audit projects."""
from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Project(Base):
    """Project model representing an SEO audit project."""
    
    __tablename__ = "projects"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True, unique=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    urls = relationship("URL", back_populates="project", cascade="all, delete-orphan")
