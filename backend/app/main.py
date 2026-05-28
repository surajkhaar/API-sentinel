from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import api_router
from app.routes.health import router as health_router
from app.db.session import engine, Base, ensure_monitored_api_expected_status_code_column, test_db_connection
from app.core.config import (
    API_CORS_ORIGINS,
    APP_ENV,
    SCHEDULER_ENABLED,
    validate_config,
)
from app.services.logging import get_logger, setup_logging
from app.services.monitoring import monitoring_service

setup_logging()
logger = get_logger(__name__)

# Validate configuration at import time
validate_config()

app = FastAPI(title="API Sentinel")

app.add_middleware(
    CORSMiddleware,
    allow_origins=API_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Health check routes at root level
app.include_router(health_router)


@app.on_event("startup")
def on_startup():
    logger.info("API Sentinel starting", extra={"environment": APP_ENV.value})
    
    # Test database connection before creating tables
    try:
        test_db_connection()
    except RuntimeError as e:
        logger.critical(f"Startup failed: {str(e)}")
        raise
    
    # Create DB tables (for dev/demo)
    try:
        Base.metadata.create_all(bind=engine)
        ensure_monitored_api_expected_status_code_column()
        logger.info("Database tables created or verified")
    except Exception as e:
        logger.critical(f"Failed to create database tables: {str(e)}", exc_info=True)
        raise
    
    # Start scheduler if enabled
    if SCHEDULER_ENABLED:
        try:
            monitoring_service.start()
            from app.db.session import SessionLocal

            db = SessionLocal()
            try:
                monitoring_service.sync_all_jobs(db)
            finally:
                db.close()
            logger.info("Monitoring scheduler initialized successfully")
        except Exception as e:
            logger.exception("Startup hook failed", exc_info=True)
            if APP_ENV.value == "production":
                raise
    else:
        logger.warning("Monitoring scheduler is disabled")


@app.on_event("shutdown")
def on_shutdown():
    if SCHEDULER_ENABLED:
        try:
            monitoring_service.shutdown()
            logger.info("API Sentinel shutdown complete")
        except Exception as e:
            logger.exception("Shutdown hook failed", exc_info=True)


app.include_router(api_router, prefix="/api")
