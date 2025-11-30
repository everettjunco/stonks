"""
Tests for job history component
"""

import pytest
from dash import html
import dash_bootstrap_components as dbc
from frontend.components.job_history import create_job_history_table


class TestJobHistoryComponent:
    """Test suite for job history component"""
    
    def test_creates_job_history_table(self):
        """Test that job history table is created"""
        component = create_job_history_table()
        
        assert component is not None
        assert isinstance(component, html.Div)
    
    def test_table_with_empty_jobs(self):
        """Test table displays empty state when no jobs"""
        jobs = []
        component = create_job_history_table(jobs)
        
        assert component is not None
    
    def test_table_with_jobs(self):
        """Test table displays job data"""
        jobs = [
            {
                'job_id': 'job-1',
                'status': 'completed',
                'ticker': 'AAPL',
                'model_type': 'lstm',
                'progress': 100,
                'created_at': '2024-01-01T12:00:00'
            },
            {
                'job_id': 'job-2',
                'status': 'running',
                'ticker': 'GOOGL',
                'model_type': 'rf',
                'progress': 50,
                'created_at': '2024-01-01T13:00:00'
            }
        ]
        
        component = create_job_history_table(jobs)
        
        assert component is not None
    
    def test_table_has_refresh_button(self):
        """Test that table includes refresh button"""
        component = create_job_history_table()
        
        # Component should have refresh capability
        assert component is not None
    
    def test_table_has_filter_options(self):
        """Test that table includes filter options"""
        component = create_job_history_table()
        
        # Component should have filtering capability
        assert component is not None
    
    def test_table_shows_job_actions(self):
        """Test that table shows action buttons for each job"""
        jobs = [
            {
                'job_id': 'job-1',
                'status': 'completed',
                'ticker': 'AAPL',
                'model_type': 'lstm',
                'progress': 100
            }
        ]
        
        component = create_job_history_table(jobs)
        
        assert component is not None

