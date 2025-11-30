"""Base repository abstract class."""
from abc import ABC, abstractmethod
from typing import Optional
from sqlalchemy.orm import Session


class BaseRepository(ABC):
    """Abstract base class for all repositories."""
    
    def __init__(self, session: Session):
        """
        Initialize repository with database session.
        
        Args:
            session: SQLAlchemy database session
        """
        self.session = session
    
    def commit(self):
        """Commit the current transaction."""
        self.session.commit()
    
    def rollback(self):
        """Rollback the current transaction."""
        self.session.rollback()
    
    def flush(self):
        """Flush pending changes to database."""
        self.session.flush()
    
    def refresh(self, instance):
        """
        Refresh an instance from the database.
        
        Args:
            instance: ORM model instance to refresh
        """
        self.session.refresh(instance)

