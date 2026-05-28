import os
from enum import Enum
from typing import List

from dotenv import load_dotenv

load_dotenv()


class AppEnvironment(str, Enum):
    """Application environment types."""
    DEVELOPMENT = "development"
    PRODUCTION = "production"


# Core application settings
APP_NAME = "API Sentinel"
APP_ENV = AppEnvironment(os.getenv("APP_ENV", AppEnvironment.DEVELOPMENT.value))
IS_PRODUCTION = APP_ENV == AppEnvironment.PRODUCTION

# Database configuration
DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise ValueError(
        "DATABASE_URL environment variable is required but not set. "
        "Please set DATABASE_URL to a valid PostgreSQL connection string (e.g., postgresql://user:pass@host:5432/dbname). "
        "For local development with Postgres, use: postgresql://postgres:postgres@localhost:5432/api_sentinel_dev"
    )
DATABASE_POOL_SIZE = int(os.getenv("DATABASE_POOL_SIZE", "20" if IS_PRODUCTION else "5"))
DATABASE_POOL_RECYCLE = int(os.getenv("DATABASE_POOL_RECYCLE", "3600"))

# JWT / Security
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", os.getenv("SECRET_KEY", "changeme"))
if JWT_SECRET_KEY == "changeme" and IS_PRODUCTION:
    raise ValueError("JWT_SECRET_KEY must be set in production")

ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))

# Monitoring configuration
MONITOR_WORKER_INTERVAL = int(os.getenv("MONITOR_WORKER_INTERVAL", "15"))
SCHEDULER_ENABLED = os.getenv("SCHEDULER_ENABLED", "true").lower() == "true"

# API CORS configuration
API_CORS_ORIGINS_STR = os.getenv(
    "API_CORS_ORIGINS",
    "http://localhost:5173" if not IS_PRODUCTION else "https://app.example.com"
)
API_CORS_ORIGINS: List[str] = [
    origin.strip() 
    for origin in API_CORS_ORIGINS_STR.split(",") 
    if origin.strip()
]

# Frontend configuration
FRONTEND_URL = os.getenv(
    "FRONTEND_URL",
    "http://localhost:5173" if not IS_PRODUCTION else "https://app.example.com"
)

# Logging configuration
LOG_LEVEL = os.getenv("LOG_LEVEL", "WARNING" if IS_PRODUCTION else "INFO")

# Notification adapters configuration
EMAIL_ENABLED = os.getenv("EMAIL_ENABLED", "false").lower() == "true"
EMAIL_PROVIDER = os.getenv("EMAIL_PROVIDER", "smtp")  # smtp, sendgrid, etc.
EMAIL_FROM_ADDRESS = os.getenv("EMAIL_FROM_ADDRESS", "noreply@api-sentinel.com")
SMTP_HOST = os.getenv("SMTP_HOST", "localhost")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USERNAME = os.getenv("SMTP_USERNAME", "")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")

SLACK_ENABLED = os.getenv("SLACK_ENABLED", "false").lower() == "true"
SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL", "")

# Validation: Slack URL required if enabled
if SLACK_ENABLED and not SLACK_WEBHOOK_URL:
    if IS_PRODUCTION:
        raise ValueError("SLACK_WEBHOOK_URL must be set when SLACK_ENABLED is true in production")


# Startup validation
def validate_config():
    """Validate configuration at startup."""
    errors = []
    
    if IS_PRODUCTION and JWT_SECRET_KEY == "changeme":
        errors.append("JWT_SECRET_KEY must not be 'changeme' in production")
    
    if errors:
        raise ValueError(f"Configuration validation errors: {'; '.join(errors)}")
