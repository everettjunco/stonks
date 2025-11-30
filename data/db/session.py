"""Database session management."""
import os
from contextlib import contextmanager
from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import NullPool, QueuePool

from data.db.models import Base


def get_database_url() -> str:
    """
    Get database URL from environment variable or return default.
    
    Returns:
        Database connection URL
    """
    return os.getenv(
        "DATABASE_URL",
        "postgresql://stonks_user:stonks_password@localhost:5432/stonks_db"
    )


def create_db_engine(database_url: str = None, **kwargs):
    """
    Create SQLAlchemy engine with appropriate settings.
    
    Args:
        database_url: Database connection URL (uses env var if not provided)
        **kwargs: Additional engine configuration
        
    Returns:
        SQLAlchemy engine instance
    """
    if database_url is None:
        database_url = get_database_url()
    
    # Default configuration
    config = {
        "pool_size": 5,
        "max_overflow": 10,
        "pool_pre_ping": True,  # Verify connections before using
        "echo": os.getenv("SQL_ECHO", "false").lower() == "true",
    }
    
    # Update with provided kwargs
    config.update(kwargs)
    
    # Use NullPool for testing to avoid connection issues
    if os.getenv("TESTING", "false").lower() == "true":
        config["poolclass"] = NullPool
    
    engine = create_engine(database_url, **config)
    return engine


# Global session factory (will be initialized by init_db)
SessionLocal = None


def init_db(database_url: str = None, create_tables: bool = False):
    """
    Initialize database session factory.
    
    Args:
        database_url: Database connection URL
        create_tables: Whether to create tables (use migrations instead in production)
    """
    global SessionLocal
    
    engine = create_db_engine(database_url)
    
    if create_tables:
        Base.metadata.create_all(bind=engine)
    
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    return engine


@contextmanager
def get_db_session() -> Generator[Session, None, None]:
    """
    Context manager for database sessions.
    
    Yields:
        Database session
        
    Example:
        with get_db_session() as session:
            session.query(StockPrice).all()
    """
    if SessionLocal is None:
        raise RuntimeError(
            "Database not initialized. Call init_db() first."
        )
    
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def get_db() -> Generator[Session, None, None]:
    """
    Dependency function for FastAPI to inject database sessions.
    
    Yields:
        Database session
    """
    if SessionLocal is None:
        raise RuntimeError(
            "Database not initialized. Call init_db() first."
        )
    
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()

