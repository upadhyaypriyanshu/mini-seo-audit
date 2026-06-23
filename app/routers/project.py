"""API endpoints for project management."""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List

from app.schemas.project import ProjectCreate, ProjectResponse
from app.schemas.url import URLCreate, URLResponse
from app.models.project import Project
from app.models.url import URL
from app.models.audit import Audit, AuditStatus
from app.database import get_db
from app.tasks.audit_task import process_url_audit

router = APIRouter(prefix="/projects", tags=["projects"])


@router.post("", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
def create_project(project: ProjectCreate, db: Session = Depends(get_db)):
    """Create a new SEO audit project."""
    # Check if project name already exists
    existing = db.query(Project).filter(Project.name == project.name).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Project with name '{project.name}' already exists"
        )
    
    db_project = Project(name=project.name)
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    return db_project


@router.get("", response_model=List[ProjectResponse])
def list_projects(skip: int = Query(0, ge=0), limit: int = Query(10, ge=1, le=100), db: Session = Depends(get_db)):
    """List all projects with pagination."""
    projects = db.query(Project).offset(skip).limit(limit).all()
    return projects


@router.get("/{project_id}", response_model=ProjectResponse)
def get_project(project_id: int, db: Session = Depends(get_db)):
    """Get a project by ID."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    return project


# URL Management under Projects


@router.post("/{project_id}/urls", response_model=URLResponse, status_code=status.HTTP_201_CREATED)
def add_url_to_project(project_id: int, url_data: URLCreate, db: Session = Depends(get_db)):
    """Add a URL to a project."""
    # Verify project exists
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    
    # Create URL
    db_url = URL(project_id=project_id, url=url_data.url)
    db.add(db_url)
    db.commit()
    db.refresh(db_url)
    
    # Create corresponding audit record
    audit = Audit(url_id=db_url.id, status=AuditStatus.PENDING)
    db.add(audit)
    db.commit()
    
    return db_url


@router.get("/{project_id}/urls", response_model=List[URLResponse])
def list_project_urls(
    project_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """List all URLs in a project."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    
    urls = db.query(URL).filter(URL.project_id == project_id).offset(skip).limit(limit).all()
    return urls


# Audit Operations


@router.post("/{project_id}/start-audit", status_code=status.HTTP_202_ACCEPTED)
def start_project_audit(project_id: int, db: Session = Depends(get_db)):
    """Start audit for all URLs in a project."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    
    # Get all pending URLs in the project
    urls = db.query(URL).filter(URL.project_id == project_id).all()
    if not urls:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No URLs found in this project"
        )
    
    # Queue audit tasks for each URL
    queued_count = 0
    for url in urls:
        audit = db.query(Audit).filter(Audit.url_id == url.id).first()
        if audit:
            # Set status to PROCESSING and queue task
            audit.status = AuditStatus.PROCESSING
            db.commit()
            process_url_audit.delay(audit.id, url.url)
            queued_count += 1
    
    return {
        "message": "Audit started",
        "project_id": project_id,
        "urls_queued": queued_count
    }

