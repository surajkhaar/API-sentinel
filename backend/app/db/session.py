from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import sessionmaker, declarative_base
from app.core.config import DATABASE_URL
import logging

logger = logging.getLogger(__name__)

# Validate DATABASE_URL is set and properly formatted
if not DATABASE_URL:
    raise RuntimeError(
        "DATABASE_URL is not configured. "
        "Please set the DATABASE_URL environment variable to a valid PostgreSQL connection string."
    )

if not isinstance(DATABASE_URL, str) or not DATABASE_URL.strip():
    raise RuntimeError(
        f"DATABASE_URL is invalid (empty or not a string). "
        f"Got: {repr(DATABASE_URL)}"
    )

engine_kwargs = {"pool_pre_ping": True}
if DATABASE_URL.startswith("sqlite"):
    engine_kwargs["connect_args"] = {"check_same_thread": False}

try:
    engine = create_engine(DATABASE_URL, **engine_kwargs)
    logger.info(f"SQLAlchemy engine created for database URL (host redacted)")
except Exception as e:
    raise RuntimeError(
        f"Failed to create SQLAlchemy engine with DATABASE_URL. "
        f"Error: {str(e)}. "
        f"Please verify DATABASE_URL is a valid connection string."
    ) from e

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def test_db_connection():
    """Test database connection at startup."""
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        logger.info("Database connection test successful")
        return True
    except Exception as e:
        logger.error(f"Database connection test failed: {str(e)}")
        raise RuntimeError(
            f"Cannot connect to database at startup. "
            f"Error: {str(e)}. "
            f"Please verify DATABASE_URL is correct and the database server is running."
        ) from e


def ensure_monitored_api_expected_status_code_column():
    """Add the expected_status_code column when upgrading older databases."""
    inspector = inspect(engine)
    if "monitored_apis" not in inspector.get_table_names():
        return

    columns = {column["name"] for column in inspector.get_columns("monitored_apis")}
    if "expected_status_code" in columns:
        return

    with engine.begin() as connection:
        connection.execute(
            text(
                "ALTER TABLE monitored_apis ADD COLUMN expected_status_code INTEGER NOT NULL DEFAULT 200"
            )
        )
