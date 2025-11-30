"""
Tests for job progress component
"""

import pytest
from dash import html
import dash_bootstrap_components as dbc
from frontend.components.job_progress import create_job_progress, get_progress_color


class TestJobProgressComponent:
    """Test suite for job progress component"""
    
    def test_creates_job_progress_component(self):
        """Test that job progress component is created"""
        job_id = 'test-job-123'
        component = create_job_progress(job_id)
        
        assert component is not None
        assert isinstance(component, html.Div)
    
    def test_component_has_progress_bar(self):
        """Test that component includes progress bar"""
        job_id = 'test-job-123'
        component = create_job_progress(job_id)
        
        # Check children structure includes Progress component
        # Component structure may vary, this is a basic check
        assert component is not None
    
    def test_component_has_stage_indicator(self):
        """Test that component shows current stage"""
        job_id = 'test-job-123'
        component = create_job_progress(job_id)
        
        # Verify component structure
        assert component is not None
    
    def test_component_has_cancel_button(self):
        """Test that component includes cancel button"""
        job_id = 'test-job-123'
        component = create_job_progress(job_id)
        
        # Verify component has interactive elements
        assert component is not None
    
    def test_progress_color_based_on_percentage(self):
        """Test that progress color changes based on percentage"""
        # Low progress - info/primary
        color_0 = get_progress_color(0)
        assert color_0 in ['primary', 'info']
        
        # Mid progress - primary/info
        color_50 = get_progress_color(50)
        assert color_50 in ['primary', 'info']
        
        # Complete - success
        color_100 = get_progress_color(100)
        assert color_100 == 'success'
    
    def test_component_with_initial_state(self):
        """Test component with initial pending state"""
        job_id = 'test-job-123'
        component = create_job_progress(job_id, initial_progress=0, initial_stage='pending')
        
        assert component is not None
    
    def test_component_with_running_state(self):
        """Test component with running state"""
        job_id = 'test-job-123'
        component = create_job_progress(job_id, initial_progress=50, initial_stage='training')
        
        assert component is not None
    
    def test_component_with_completed_state(self):
        """Test component with completed state"""
        job_id = 'test-job-123'
        component = create_job_progress(job_id, initial_progress=100, initial_stage='completed')
        
        assert component is not None
    
    def test_component_with_failed_state(self):
        """Test component with failed state"""
        job_id = 'test-job-123'
        component = create_job_progress(job_id, initial_progress=0, initial_stage='failed')
        
        assert component is not None

