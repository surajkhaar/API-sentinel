"""Health check routes for deployment monitoring."""

from fastapi import APIRouter, HTTPException
from sqlalchemy import text

from app.db.session import SessionLocal
from app.services.logging import get_logger
from app.services.monitoring import monitoring_service
from app.core.config import SCHEDULER_ENABLED

router = APIRouter(tags=["health"])
logger = get_logger(__name__)


@router.get("/health")
async def health_check():
    """
    Basic health check endpoint.
    
    Returns 200 if the application is responsive and database is accessible.
    Returns 503 if any critical component is down.
    """
    status = {
        "status": "ok",
        "database": "unknown",
        "scheduler": "unknown",
    }
    
    # Check database connectivity
    try:
        db = SessionLocal()
        try:
            db.execute(text("SELECT 1"))
            status["database"] = "connected"
        finally:
            db.close()
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        status["database"] = "disconnected"
        status["status"] = "degraded"
        raise HTTPException(status_code=503, detail=status)
    
    # Check scheduler status
    if SCHEDULER_ENABLED:
        try:
            scheduler_running = monitoring_service.scheduler.running
            status["scheduler"] = "running" if scheduler_running else "stopped"
            if not scheduler_running:
                status["status"] = "degraded"
        except Exception as e:
            logger.error(f"Scheduler health check failed: {e}")
            status["scheduler"] = "unknown"
            status["status"] = "degraded"
    else:
        status["scheduler"] = "disabled"
    
    return status


@router.get("/healthz")
async def healthz():
    """
    Kubernetes-style health check endpoint.
    
    Used by load balancers to verify app is healthy.
    Returns 200 if ok, 503 if degraded.
    """
    status = {
        "status": "ok",
        "database": "unknown",
        "scheduler": "unknown",
    }
    
    # Check database connectivity
    try:
        db = SessionLocal()
        try:
            db.execute(text("SELECT 1"))
            status["database"] = "connected"
        finally:
            db.close()
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        status["database"] = "disconnected"
        raise HTTPException(status_code=503, detail="Database connection failed")
    
    # Check scheduler status if enabled
    if SCHEDULER_ENABLED:
        try:
            scheduler_running = monitoring_service.scheduler.running
            status["scheduler"] = "running" if scheduler_running else "stopped"
            if not scheduler_running:
                raise HTTPException(status_code=503, detail="Scheduler is not running")
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Scheduler health check failed: {e}")
            raise HTTPException(status_code=503, detail="Scheduler check failed")
    else:
        status["scheduler"] = "disabled"
    
    return status


@router.get("/ready")
async def readiness():
    """
    Readiness probe endpoint.
    
    Indicates if the service is ready to accept traffic.
    Returns 200 if ready, 503 if not ready.
    """
    try:
        db = SessionLocal()
        try:
            # Try a simple query
            db.execute(text("SELECT 1"))
        finally:
            db.close()
        
        # If scheduler is enabled, check it's running
        if SCHEDULER_ENABLED and not monitoring_service.scheduler.running:
            raise HTTPException(status_code=503, detail="Scheduler not ready")
        
        return {"status": "ready"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Readiness check failed: {e}")
        raise HTTPException(status_code=503, detail="Service not ready")
