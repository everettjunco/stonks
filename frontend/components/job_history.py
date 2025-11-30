"""
Job history panel component
"""

from typing import List, Dict, Any
from dash import html, dcc
import dash_bootstrap_components as dbc
from frontend.components.job_progress import create_mini_job_progress


def get_status_badge(status: str) -> dbc.Badge:
    """
    Get status badge with appropriate color.
    
    Args:
        status: Job status
        
    Returns:
        Bootstrap badge component
    """
    color_map = {
        'pending': 'secondary',
        'started': 'info',
        'running': 'primary',
        'completed': 'success',
        'failed': 'danger',
        'cancelled': 'warning'
    }
    
    color = color_map.get(status, 'secondary')
    
    return dbc.Badge(
        status.upper(),
        color=color,
        className='me-1'
    )


def create_job_history_table(jobs: List[Dict[str, Any]] = None) -> html.Div:
    """
    Create job history table component.
    
    Args:
        jobs: List of job dictionaries with status information
        
    Returns:
        Dash component for job history table
    """
    jobs = jobs or []
    
    # Header with title and controls
    header = dbc.Row([
        dbc.Col([
            html.H4([
                html.I(className='fas fa-history me-2'),
                'Job History'
            ], className='mb-0'),
        ], width=6),
        dbc.Col([
            dbc.ButtonGroup([
                dbc.Button(
                    [html.I(className='fas fa-sync-alt me-1'), 'Refresh'],
                    id='job-history-refresh-btn',
                    color='primary',
                    size='sm',
                    outline=True
                ),
                dbc.Button(
                    [html.I(className='fas fa-trash me-1'), 'Clear Completed'],
                    id='job-history-clear-btn',
                    color='secondary',
                    size='sm',
                    outline=True
                ),
            ], className='float-end'),
        ], width=6),
    ], className='mb-3')
    
    # Filter controls
    filters = dbc.Row([
        dbc.Col([
            dbc.Label('Status Filter:', className='me-2 small'),
            dbc.Select(
                id='job-history-status-filter',
                options=[
                    {'label': 'All', 'value': 'all'},
                    {'label': 'Running', 'value': 'running'},
                    {'label': 'Completed', 'value': 'completed'},
                    {'label': 'Failed', 'value': 'failed'},
                ],
                value='all',
                size='sm',
                style={'width': '150px', 'display': 'inline-block'}
            ),
        ], width=12),
    ], className='mb-3')
    
    # Create table rows
    if not jobs:
        table_content = dbc.Alert(
            [
                html.I(className='fas fa-info-circle me-2'),
                'No jobs in history. Start a training job to see it here.'
            ],
            color='info',
            className='mb-0'
        )
    else:
        # Table rows
        table_rows = []
        
        for job in jobs[:10]:  # Show last 10 jobs
            job_id = job.get('job_id', 'N/A')
            status = job.get('status', 'unknown')
            ticker = job.get('ticker', 'N/A')
            model_type = job.get('model_type', 'N/A')
            progress = job.get('progress', 0)
            stage = job.get('stage', 'pending')
            created_at = job.get('created_at', 'N/A')
            
            # Format created_at timestamp
            if created_at != 'N/A':
                try:
                    from datetime import datetime
                    dt = datetime.fromisoformat(created_at)
                    created_at = dt.strftime('%Y-%m-%d %H:%M')
                except:
                    pass
            
            row = html.Tr([
                # Job ID (truncated)
                html.Td(
                    html.Code(job_id[:12] + '...', style={'fontSize': '12px'}),
                    style={'verticalAlign': 'middle'}
                ),
                
                # Status badge
                html.Td(
                    get_status_badge(status),
                    style={'verticalAlign': 'middle'}
                ),
                
                # Ticker
                html.Td(
                    html.Strong(ticker),
                    style={'verticalAlign': 'middle'}
                ),
                
                # Model Type
                html.Td(
                    model_type.upper(),
                    style={'verticalAlign': 'middle'}
                ),
                
                # Progress
                html.Td(
                    create_mini_job_progress(job_id, progress, stage),
                    style={'verticalAlign': 'middle'}
                ),
                
                # Created
                html.Td(
                    html.Small(created_at, className='text-muted'),
                    style={'verticalAlign': 'middle'}
                ),
                
                # Actions
                html.Td([
                    dbc.ButtonGroup([
                        dbc.Button(
                            html.I(className='fas fa-eye'),
                            id={'type': 'view-job-btn', 'index': job_id},
                            color='primary',
                            size='sm',
                            outline=True,
                            disabled=status not in ('completed', 'failed')
                        ),
                        dbc.Button(
                            html.I(className='fas fa-trash'),
                            id={'type': 'delete-job-btn', 'index': job_id},
                            color='danger',
                            size='sm',
                            outline=True
                        ),
                    ], size='sm'),
                ], style={'verticalAlign': 'middle'}),
            ])
            
            table_rows.append(row)
        
        # Create table
        table_content = dbc.Table([
            html.Thead(html.Tr([
                html.Th('Job ID', style={'width': '15%'}),
                html.Th('Status', style={'width': '10%'}),
                html.Th('Ticker', style={'width': '10%'}),
                html.Th('Model', style={'width': '10%'}),
                html.Th('Progress', style={'width': '20%'}),
                html.Th('Created', style={'width': '15%'}),
                html.Th('Actions', style={'width': '15%'}),
            ])),
            html.Tbody(table_rows),
        ], bordered=True, hover=True, responsive=True, striped=True, size='sm')
    
    # Complete component
    component = html.Div([
        header,
        filters,
        html.Hr(),
        html.Div(
            table_content,
            id='job-history-table-container'
        ),
        
        # Auto-refresh interval
        dcc.Interval(
            id='job-history-refresh-interval',
            interval=10000,  # 10 seconds
            n_intervals=0
        ),
    ], id='job-history-panel')
    
    return component

