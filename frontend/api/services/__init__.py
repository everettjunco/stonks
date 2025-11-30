"""
Backend service wrappers
"""

from frontend.api.services.data_service import DataService
from frontend.api.services.model_service import ModelService
from frontend.api.services.job_service import JobService
from frontend.api.services.prediction_service import PredictionService
from frontend.api.services.config_service import ConfigService

__all__ = [
    "DataService",
    "ModelService",
    "JobService",
    "PredictionService",
    "ConfigService"
]

