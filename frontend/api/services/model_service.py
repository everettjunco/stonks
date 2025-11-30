"""
Model service for training and managing models
"""

from typing import Optional, Dict, Any, List
from frontend.api.client import APIClient


class ModelService:
    """Service for interacting with model endpoints"""
    
    def __init__(self, client: APIClient):
        """
        Initialize model service.
        
        Args:
            client: API client instance
        """
        self.client = client
        self.base_path = "/api/v1/models"
    
    def train_model(self, request_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Start a model training job.
        
        Args:
            request_data: Training configuration including:
                - ticker: Stock ticker
                - model_type: Type of model (lstm, random_forest, arima)
                - parameters: Model hyperparameters
                - preprocessing: Preprocessing configuration
                - features: Feature engineering configuration
                
        Returns:
            Dictionary containing job_id and status
        """
        return self.client.post(f"{self.base_path}/train", json=request_data)
    
    def list_models(self, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        List trained models.
        
        Args:
            filters: Optional filters (ticker, model_type, date_range, etc.)
            
        Returns:
            List of model metadata
        """
        params = filters if filters else {}
        result = self.client.get(self.base_path, params=params)
        return result if result else []
    
    def get_model(self, model_id: str) -> Dict[str, Any]:
        """
        Get detailed information about a specific model.
        
        Args:
            model_id: Unique model identifier
            
        Returns:
            Model details including metrics, configuration, and metadata
        """
        return self.client.get(f"{self.base_path}/{model_id}")
    
    def delete_model(self, model_id: str) -> None:
        """
        Soft delete a model.
        
        Args:
            model_id: Unique model identifier
        """
        self.client.delete(f"{self.base_path}/{model_id}")
    
    def get_model_predictions(self, model_id: str) -> Dict[str, Any]:
        """
        Get predictions made by a model.
        
        Args:
            model_id: Unique model identifier
            
        Returns:
            Model predictions data
        """
        return self.client.get(f"{self.base_path}/{model_id}/predictions")

