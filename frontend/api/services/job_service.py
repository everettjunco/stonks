"""
Job service for tracking async jobs
"""

from typing import Dict, Any
from frontend.api.client import APIClient


class JobService:
    """Service for interacting with job endpoints"""
    
    def __init__(self, client: APIClient):
        """
        Initialize job service.
        
        Args:
            client: API client instance
        """
        self.client = client
        self.base_path = "/api/v1/jobs"
    
    def get_status(self, job_id: str) -> Dict[str, Any]:
        """
        Get job status.
        
        Args:
            job_id: Unique job identifier
            
        Returns:
            Job status including progress, stage, and message
        """
        return self.client.get(f"{self.base_path}/{job_id}")
    
    def get_results(self, job_id: str) -> Dict[str, Any]:
        """
        Get job results (for completed jobs).
        
        Args:
            job_id: Unique job identifier
            
        Returns:
            Job results including metrics, predictions, and artifacts
        """
        return self.client.get(f"{self.base_path}/{job_id}/results")
    
    def cancel_job(self, job_id: str) -> Dict[str, Any]:
        """
        Cancel a running job.
        
        Args:
            job_id: Unique job identifier
            
        Returns:
            Updated job status
        """
        return self.client.post(f"{self.base_path}/{job_id}/cancel")
    
    def list_jobs(self, filters: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        List jobs with optional filters.
        
        Args:
            filters: Optional filters (status, ticker, date_range, etc.)
            
        Returns:
            List of jobs
        """
        params = filters if filters else {}
        return self.client.get(self.base_path, params=params)

