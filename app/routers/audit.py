"""API endpoints for audit management."""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List

from app.schemas.audit import AuditResponse, DashboardResponse
from app.models.audit import Audit, AuditStatus
from app.models.url import URL
from app.models.project import Project
from app.database import get_db
from app.tasks.audit_task import process_url_audit

router = APIRouter(prefix="/audits", tags=["audits"])


@router.get("", response_model=List[AuditResponse])
def list_audits(
    project_id: int = Query(None),
    status_filter: str = Query(None),
    search_url: str = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    order_by: str = Query("created_at", regex="^(created_at|status|url_id)$"),
    order_dir: str = Query("desc", regex="^(asc|desc)$"),
    db: Session = Depends(get_db),
):
    """
    List audits with filtering, searching, and pagination.
    
    - **project_id**: Filter by project ID
    - **status_filter**: Filter by audit status (PENDING, PROCESSING, COMPLETED, FAILED)
    - **search_url**: Search by URL substring
    - **order_by**: Order by field (created_at, status, url_id)
    - **order_dir**: Order direction (asc, desc)
    """
    query = db.query(Audit).join(URL)
    
    # Filter by project if provided
    if project_id:
        query = query.filter(URL.project_id == project_id)
    
    # Filter by status if provided
    if status_filter:
        query = query.filter(Audit.status == status_filter)
    
    # Search by URL if provided
    if search_url:
        query = query.filter(URL.url.ilike(f"%{search_url}%"))
    
    # Order by
    order_column = getattr(Audit, order_by) if order_by in ["created_at", "status"] else getattr(URL, "id")
    if order_dir == "desc":
        query = query.order_by(order_column.desc())
    else:
        query = query.order_by(order_column.asc())
    
    audits = query.offset(skip).limit(limit).all()
    return audits


@router.get("/{audit_id}", response_model=AuditResponse)
def get_audit(audit_id: int, db: Session = Depends(get_db)):
    """Get an audit by ID."""
    audit = db.query(Audit).filter(Audit.id == audit_id).first()
    if not audit:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Audit not found")
    return audit


@router.post("/{audit_id}/retry", status_code=status.HTTP_202_ACCEPTED)
def retry_audit(audit_id: int, db: Session = Depends(get_db)):
    """Retry a failed audit."""
    audit = db.query(Audit).filter(Audit.id == audit_id).first()
    if not audit:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Audit not found")
    
    if audit.status != AuditStatus.FAILED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Can only retry failed audits. Current status: {audit.status}"
        )
    
    # Get the URL
    url = db.query(URL).filter(URL.id == audit.url_id).first()
    if not url:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="URL not found")
    
    # Reset audit status and queue task
    audit.status = AuditStatus.PROCESSING
    audit.error_message = None
    db.commit()
    
    process_url_audit.delay(audit.id, url.url)
    
    return {
        "message": "Audit retry queued",
        "audit_id": audit_id
    }


@router.delete("/{audit_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_audit(audit_id: int, db: Session = Depends(get_db)):
    """Delete an audit."""
    db_audit = db.query(Audit).filter(Audit.id == audit_id).first()
    if not db_audit:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Audit not found")
    
    db.delete(db_audit)
    db.commit()
    return None


@router.get("/dashboard/{project_id}", response_model=DashboardResponse)
def get_dashboard(project_id: int, db: Session = Depends(get_db)):
    """Get dashboard statistics for a project."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    
    # Get all audits for project
    audits = (
        db.query(Audit)
        .join(URL)
        .filter(URL.project_id == project_id)
        .all()
    )
    
    total_urls = len(audits)
    completed = sum(1 for a in audits if a.status == AuditStatus.COMPLETED)
    failed = sum(1 for a in audits if a.status == AuditStatus.FAILED)
    pending = sum(1 for a in audits if a.status == AuditStatus.PENDING)
    processing = sum(1 for a in audits if a.status == AuditStatus.PROCESSING)
    
    # Calculate average word count
    completed_audits = [a for a in audits if a.status == AuditStatus.COMPLETED and a.word_count]
    avg_word_count = (
        sum(a.word_count for a in completed_audits) / len(completed_audits)
        if completed_audits
        else 0.0
    )
    
    return DashboardResponse(
        total_urls=total_urls,
        completed=completed,
        failed=failed,
        pending=pending,
        processing=processing,
        average_word_count=avg_word_count,
    )
