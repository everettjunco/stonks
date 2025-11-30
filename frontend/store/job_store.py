"""
Job status store for managing active job states
"""

import threading
from typing import Dict, Optional, List
from datetime import datetime


class JobStore:
    """
    Thread-safe in-memory store for active job statuses.
    
    Manages job state across the application with thread-safe operations.
    """
    
    def __init__(self):
        """Initialize job store"""
        self._jobs: Dict[str, dict] = {}
        self._lock = threading.Lock()
    
    def update_job(self, job_id: str, status_data: dict):
        """
        Update job status.
        
        Args:
            job_id: Job identifier
            status_data: Status data to update/merge
        """
        with self._lock:
            if job_id not in self._jobs:
                self._jobs[job_id] = {
                    'job_id': job_id,
                    'created_at': datetime.now().isoformat()
                }
            
            # Merge new status data
            self._jobs[job_id].update(status_data)
            self._jobs[job_id]['last_updated'] = datetime.now().isoformat()
    
    def get_job(self, job_id: str) -> Optional[dict]:
        """
        Retrieve job status.
        
        Args:
            job_id: Job identifier
            
        Returns:
            Job status dict or None if not found
        """
        with self._lock:
            return self._jobs.get(job_id, None)
    
    def clear_job(self, job_id: str) -> bool:
        """
        Remove completed/failed job from store.
        
        Args:
            job_id: Job identifier
            
        Returns:
            True if job was removed, False if not found
        """
        with self._lock:
            if job_id in self._jobs:
                del self._jobs[job_id]
                return True
            return False
    
    def get_all_jobs(self) -> List[dict]:
        """
        Get all active jobs.
        
        Returns:
            List of job status dicts
        """
        with self._lock:
            return list(self._jobs.values())
    
    def get_jobs_by_status(self, status: str) -> List[dict]:
        """
        Get jobs by status.
        
        Args:
            status: Job status (pending, running, completed, failed)
            
        Returns:
            List of matching job status dicts
        """
        with self._lock:
            return [
                job for job in self._jobs.values()
                if job.get('status') == status
            ]
    
    def get_user_jobs(self, user_id: str) -> List[dict]:
        """
        Get jobs for a specific user.
        
        Currently uses 'default' as user_id in shared API key mode.
        Future: Will filter by actual user_id from authentication.
        
        Args:
            user_id: User identifier (currently 'default').
            
        Returns:
            List of job status dicts for the user.
        """
        with self._lock:
            # In shared API key mode, return all jobs for 'default' user
            # Future: Filter based on user_id field in job data
            if user_id == 'default':
                # All jobs belong to default user in shared key mode
                return list(self._jobs.values())
            
            # Future implementation:
            # return [
            #     job for job in self._jobs.values()
            #     if job.get('user_id') == user_id
            # ]
            return []
    
    def get_user_jobs_by_status(self, user_id: str, status: str) -> List[dict]:
        """
        Get jobs for a specific user filtered by status.
        
        Args:
            user_id: User identifier (currently 'default').
            status: Job status (pending, running, completed, failed).
            
        Returns:
            List of matching job status dicts.
        """
        user_jobs = self.get_user_jobs(user_id)
        return [
            job for job in user_jobs
            if job.get('status') == status
        ]
    
    def clear_completed(self):
        """Remove all completed jobs from store"""
        with self._lock:
            completed_ids = [
                job_id for job_id, job in self._jobs.items()
                if job.get('status') in ('completed', 'failed')
            ]
            
            for job_id in completed_ids:
                del self._jobs[job_id]
    
    def job_exists(self, job_id: str) -> bool:
        """
        Check if job exists in store.
        
        Args:
            job_id: Job identifier
            
        Returns:
            True if job exists
        """
        with self._lock:
            return job_id in self._jobs
    
    def get_job_count(self) -> int:
        """
        Get total number of jobs in store.
        
        Returns:
            Job count
        """
        with self._lock:
            return len(self._jobs)
    
    def clear_all(self):
        """Clear all jobs from store"""
        with self._lock:
            self._jobs.clear()


# Global job store instance
_job_store = None


def get_job_store() -> JobStore:
    """
    Get global job store instance.
    
    Returns:
        JobStore instance
    """
    global _job_store
    if _job_store is None:
        _job_store = JobStore()
    return _job_store

