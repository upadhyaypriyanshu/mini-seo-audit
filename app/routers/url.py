"""API endpoints for URL-specific operations."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.schemas.url import URLResponse
from app.models.url import URL
from app.database import get_db

router = APIRouter(prefix="/urls", tags=["urls"])


@router.get("/{url_id}", response_model=URLResponse)
def get_url(url_id: int, db: Session = Depends(get_db)):
    """Get a URL by ID."""
    url = db.query(URL).filter(URL.id == url_id).first()
    if not url:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="URL not found")
    return url


@router.delete("/{url_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_url(url_id: int, db: Session = Depends(get_db)):
    """Delete a URL."""
    db_url = db.query(URL).filter(URL.id == url_id).first()
    if not db_url:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="URL not found")
    
    db.delete(db_url)
    db.commit()
    return None
