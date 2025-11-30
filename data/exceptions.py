# my_project/data/exceptions.py
import logging

logger = logging.getLogger(__name__)

class DataError(Exception):
    """Base exception for data-related errors."""
    pass

class SchemaValidationError(DataError):
    """Raised when data does not meet schema requirements."""
    pass

class DataStaleError(DataError):
    """Raised when cached data is found stale or unusable."""
    pass

class DataNotFoundError(DataError):
    """Raised when required data cannot be fetched or retrieved."""
    pass

class ImputationError(DataError):
    """Raised when data imputation fails or is not possible."""
    pass

class TransformationError(DataError):
    """Raised when a required data transformation fails or is not applicable."""
    pass

class DataProcessingError(DataError):
    """Raised when unexpected processing issues occur with fetched data."""
    pass

