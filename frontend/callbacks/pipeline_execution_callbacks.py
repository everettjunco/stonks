"""
Pipeline Execution Callbacks

Handles pipeline submission, progress tracking, and real-time updates.
Following TDD/RGR principles - GREEN phase implementation.
"""

from typing import Dict, Any, Tuple, List
from datetime import datetime, timedelta
from dash import html, callback, Input, Output, State, dcc
from dash.exceptions import PreventUpdate
import dash_bootstrap_components as dbc

from frontend.utils.config_builder import build_pipeline_config, extract_config_from_stores


# Stage definitions with progress ranges
STAGES = {
    'data_loading': {'name': 'Data Loading', 'range': (0, 20), 'icon': 'fas fa-database'},
    'preprocessing': {'name': 'Preprocessing', 'range': (20, 40), 'icon': 'fas fa-filter'},
    'feature_engineering': {'name': 'Feature Engineering', 'range': (40, 60), 'icon': 'fas fa-project-diagram'},
    'model_training': {'name': 'Model Training', 'range': (60, 85), 'icon': 'fas fa-brain'},
    'evaluation': {'name': 'Evaluation', 'range': (85, 100), 'icon': 'fas fa-chart-line'}
}


def handle_progress_update(update_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Handle progress update from WebSocket or polling.
    
    Args:
        update_data: Progress update data from backend
        
    Returns:
        Updated pipeline state dictionary
    """
    if not update_data:
        return {}
    
    state = {
        'job_id': update_data.get('job_id'),
        'progress': update_data.get('progress', 0),
        'current_stage': update_data.get('stage', 'unknown'),
        'status': update_data.get('status', 'running'),
        'logs': update_data.get('logs', [])
    }
    
    # Add timestamp
    if 'message' in update_data:
        timestamp = datetime.now().strftime('[%Y-%m-%d %H:%M:%S]')
        log_entry = f"{timestamp} {update_data['message']}"
        if 'logs' in state:
            state['logs'].append(log_entry)
        else:
            state['logs'] = [log_entry]
    
    # Handle completion
    if update_data.get('progress', 0) >= 100 or update_data.get('status') == 'completed':
        state['status'] = 'completed'
        state['progress'] = 100
    
    # Handle errors
    if update_data.get('status') == 'failed' or 'error' in update_data:
        state['status'] = 'failed'
        error_msg = update_data.get('error', 'Unknown error occurred')
        timestamp = datetime.now().strftime('[%Y-%m-%d %H:%M:%S]')
        state['logs'].append(f"{timestamp} ERROR: {error_msg}")
    
    return state


def update_progress_display(pipeline_state: Dict[str, Any]) -> Tuple[str, int, str]:
    """
    Update overall progress display.
    
    Args:
        pipeline_state: Current pipeline state
        
    Returns:
        Tuple of (progress_text, progress_value, progress_color)
    """
    if not pipeline_state:
        return '0%', 0, 'info'
    
    progress = pipeline_state.get('progress', 0)
    status = pipeline_state.get('status', 'idle')
    
    # Determine color based on status
    if status == 'completed':
        color = 'success'
    elif status == 'failed':
        color = 'danger'
    elif status == 'running':
        color = 'primary'
    else:
        color = 'info'
    
    return f'{progress}%', progress, color


def update_stage_display(stage: str, progress: int) -> html.Div:
    """
    Update current stage display.
    
    Args:
        stage: Current stage name
        progress: Current progress percentage
        
    Returns:
        Display element for current stage
    """
    if not stage or stage not in STAGES:
        return html.Div([
            html.H4([
                html.I(className='fas fa-spinner fa-spin me-2'),
                'Initializing...'
            ], className='text-center text-muted')
        ])
    
    stage_info = STAGES[stage]
    
    return html.Div([
        html.H4([
            html.I(className=f'{stage_info["icon"]} me-2 text-primary'),
            stage_info['name']
        ], className='text-center mb-3'),
        html.P(
            f'Progress: {progress}%',
            className='text-center text-muted'
        )
    ])


def update_stage_indicators(current_stage: str, progress: int) -> List[Tuple[str, int, str]]:
    """
    Update individual stage indicators.
    
    Args:
        current_stage: Current pipeline stage
        progress: Overall progress percentage
        
    Returns:
        List of (icon_color, progress_value, status_color) for each stage
    """
    results = []
    
    stage_list = list(STAGES.keys())
    current_index = stage_list.index(current_stage) if current_stage in stage_list else -1
    
    for idx, (stage_key, stage_info) in enumerate(STAGES.items()):
        start, end = stage_info['range']
        
        if idx < current_index:
            # Completed stage
            icon_color = 'success'
            stage_progress = 100
            status_color = 'success'
        elif idx == current_index:
            # Current stage
            icon_color = 'primary'
            # Calculate stage-specific progress
            if end > start:
                stage_progress = min(100, max(0, (progress - start) / (end - start) * 100))
            else:
                stage_progress = 0
            status_color = 'primary'
        else:
            # Not started
            icon_color = 'secondary'
            stage_progress = 0
            status_color = 'secondary'
        
        results.append((icon_color, stage_progress, status_color))
    
    return results


def update_log_viewer(pipeline_state: Dict[str, Any]) -> html.Div:
    """
    Update log viewer with latest logs.
    
    Args:
        pipeline_state: Current pipeline state with logs
        
    Returns:
        Formatted log display
    """
    if not pipeline_state or 'logs' not in pipeline_state:
        return html.P('Waiting for pipeline to start...', className='text-muted')
    
    logs = pipeline_state.get('logs', [])
    
    if not logs:
        return html.P('No logs yet...', className='text-muted')
    
    # Create log entries
    log_elements = []
    for log in logs:
        # Color code based on content
        if 'ERROR' in log or 'FAIL' in log:
            color = 'text-danger'
        elif 'WARNING' in log or 'WARN' in log:
            color = 'text-warning'
        elif 'SUCCESS' in log or 'COMPLETE' in log:
            color = 'text-success'
        else:
            color = 'text-dark'
        
        log_elements.append(html.P(log, className=f'{color} mb-1'))
    
    return html.Div(log_elements)


def calculate_elapsed_time(start_time: str) -> str:
    """
    Calculate elapsed time since start.
    
    Args:
        start_time: ISO format start timestamp
        
    Returns:
        Formatted elapsed time string (H:MM:SS)
    """
    if not start_time:
        return '0:00:00'
    
    try:
        start = datetime.fromisoformat(start_time)
        elapsed = datetime.now() - start
        
        hours = int(elapsed.total_seconds() // 3600)
        minutes = int((elapsed.total_seconds() % 3600) // 60)
        seconds = int(elapsed.total_seconds() % 60)
        
        if hours > 0:
            return f'{hours}:{minutes:02d}:{seconds:02d}'
        else:
            return f'{minutes}:{seconds:02d}'
    except (ValueError, TypeError):
        return '0:00:00'


def calculate_eta(start_time: str, progress: int) -> str:
    """
    Calculate estimated time remaining.
    
    Args:
        start_time: ISO format start timestamp
        progress: Current progress percentage (0-100)
        
    Returns:
        Formatted ETA string
    """
    if not start_time or progress <= 0:
        return 'Calculating...'
    
    try:
        start = datetime.fromisoformat(start_time)
        elapsed = datetime.now() - start
        elapsed_seconds = elapsed.total_seconds()
        
        if progress >= 100:
            return 'Complete'
        
        # Estimate total time based on current progress
        estimated_total = elapsed_seconds / (progress / 100.0)
        remaining = estimated_total - elapsed_seconds
        
        if remaining < 0:
            return '--'
        
        minutes = int(remaining // 60)
        seconds = int(remaining % 60)
        
        if minutes > 60:
            hours = minutes // 60
            minutes = minutes % 60
            return f'~{hours}h {minutes}m'
        else:
            return f'~{minutes}m {seconds}s'
    except (ValueError, TypeError, ZeroDivisionError):
        return 'Calculating...'


def update_button_states(pipeline_state: Dict[str, Any]) -> Tuple[bool, bool]:
    """
    Update button states based on pipeline status.
    
    Args:
        pipeline_state: Current pipeline state
        
    Returns:
        Tuple of (cancel_disabled, view_disabled)
    """
    if not pipeline_state:
        return True, True
    
    status = pipeline_state.get('status', 'idle')
    
    if status == 'running':
        cancel_disabled = False
        view_disabled = True
    elif status == 'completed':
        cancel_disabled = True
        view_disabled = False
    else:
        cancel_disabled = True
        view_disabled = True
    
    return cancel_disabled, view_disabled


def cancel_pipeline(n_clicks: int, job_id: str) -> str:
    """
    Cancel running pipeline.
    
    Args:
        n_clicks: Number of times cancel button clicked
        job_id: Job ID to cancel
        
    Returns:
        Status message
        
    Raises:
        PreventUpdate: If button not clicked or no job ID
    """
    if not n_clicks or not job_id:
        raise PreventUpdate
    
    # TODO: Implement actual API call to cancel job
    # For now, return a placeholder message
    return f"Cancellation requested for job {job_id}"


# Note: The actual callback registration would go in the main app
# These are helper functions that can be called from callbacks
# Actual @callback decorators would be added when integrating with the app

