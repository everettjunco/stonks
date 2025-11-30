"""
Prediction service for generating forecasts
"""

from typing import Dict, Any, List
from frontend.api.client import APIClient


class PredictionService:
    """Service for interacting with prediction endpoints"""
    
    def __init__(self, client: APIClient):
        """
        Initialize prediction service.
        
        Args:
            client: API client instance
        """
        self.client = client
        self.base_path = "/api/v1/predictions"
    
    def generate_prediction(self, request_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate a single prediction.
        
        Args:
            request_data: Prediction request including:
                - model_id: ID of model to use
                - steps: Number of steps to predict
                - start_date: Optional start date
                
        Returns:
            Prediction results
        """
        return self.client.post(f"{self.base_path}/generate", json=request_data)
    
    def batch_predict(self, requests: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Generate batch predictions.
        
        Args:
            requests: List of prediction requests
            
        Returns:
            List of prediction results
        """
        return self.client.post(f"{self.base_path}/batch", json={"requests": requests})
    
    def get_prediction(self, prediction_id: str) -> Dict[str, Any]:
        """
        Get a specific prediction by ID.
        
        Args:
            prediction_id: Unique prediction identifier
            
        Returns:
            Prediction details
        """
        return self.client.get(f"{self.base_path}/{prediction_id}")
    
    def list_predictions(self, filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """
        List predictions with optional filters.
        
        Args:
            filters: Optional filters (model_id, date_range, etc.)
            
        Returns:
            List of predictions
        """
        params = filters if filters else {}
        result = self.client.get(self.base_path, params=params)
        return result if result else []

