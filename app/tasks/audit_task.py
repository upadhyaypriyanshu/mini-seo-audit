"""Celery tasks for running SEO audits asynchronously."""
from celery import Celery
from app.core.config import settings
from app.services.seo_service import SEOService
from app.database import SessionLocal
from app.models.audit import Audit, AuditStatus

# Initialize Celery app
celery_app = Celery(
    "seo_audit",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
)


@celery_app.task(bind=True, max_retries=2)
def process_url_audit(self, audit_id: int, url: str):
    """
    Process audit for a given URL and save results.
    
    Retries up to 2 times on failure.
    """
    db = SessionLocal()
    try:
        # Get audit record
        audit = db.query(Audit).filter(Audit.id == audit_id).first()
        if not audit:
            print(f"Audit {audit_id} not found")
            return {"audit_id": audit_id, "status": "failed", "error": "Audit not found"}
        
        # Initialize SEO service and run audit
        seo_service = SEOService()
        results = seo_service.audit_url(url)
        
        # Update audit record
        audit.status = AuditStatus.COMPLETED if not results.get("error_message") else AuditStatus.FAILED
        audit.title = results.get("title")
        audit.meta_description = results.get("meta_description")
        audit.h1_count = results.get("h1_count")
        audit.word_count = results.get("word_count")
        audit.status_code = results.get("status_code")
        audit.error_message = results.get("error_message")
        
        db.commit()
        
        return {
            "audit_id": audit_id,
            "status": audit.status,
            "results": results,
        }
    except Exception as e:
        print(f"Error processing audit {audit_id}: {str(e)}")
        
        # Update audit with error
        try:
            audit = db.query(Audit).filter(Audit.id == audit_id).first()
            if audit:
                audit.status = AuditStatus.FAILED
                audit.error_message = f"Task error: {str(e)}"
                db.commit()
        except:
            pass
        
        # Retry the task
        try:
            raise self.retry(countdown=60)  # Retry after 60 seconds
        except self.MaxRetriesExceededError:
            return {"audit_id": audit_id, "status": "failed", "error": str(e)}
    finally:
        db.close()
