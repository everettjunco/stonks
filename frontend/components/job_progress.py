"""
Job progress component for displaying real-time job status
"""

from dash import html, dcc
import dash_bootstrap_components as dbc


def get_progress_color(progress: float) -> str:
    """
    Get progress bar color based on completion percentage.
    
    Args:
        progress: Progress percentage (0-100)
        
    Returns:
        Bootstrap color name
    """
    if progress >= 100:
        return 'success'
    elif progress >= 75:
        return 'info'
    elif progress >= 25:
        return 'primary'
    else:
        return 'info'


def get_stage_icon(stage: str) -> str:
    """
    Get Font Awesome icon for stage.
    
    Args:
        stage: Stage name
        
    Returns:
        Font Awesome icon class
    """
    icon_map = {
        'pending': 'fas fa-clock',
        'initializing': 'fas fa-cog fa-spin',
        'data_loading': 'fas fa-download',
        'preprocessing': 'fas fa-filter',
        'feature_engineering': 'fas fa-magic',
        'training': 'fas fa-brain',
        'evaluation': 'fas fa-chart-line',
        'completed': 'fas fa-check-circle',
        'failed': 'fas fa-times-circle',
    }
    
    return icon_map.get(stage, 'fas fa-cog')


def create_job_progress(
    job_id: str,
    initial_progress: float = 0,
    initial_stage: str = 'pending',
    initial_message: str = 'Job queued...'
) -> html.Div:
    """
    Create job progress component.
    
    Args:
        job_id: Job identifier
        initial_progress: Initial progress percentage
        initial_stage: Initial stage name
        initial_message: Initial status message
        
    Returns:
        Dash component for job progress display
    """
    # Determine status color
    progress_color = get_progress_color(initial_progress)
    stage_icon = get_stage_icon(initial_stage)
    
    # Build component
    component = html.Div([
        # Hidden job ID store
        html.Div(job_id, id=f'job-{job_id}-id', style={'display': 'none'}),
        
        # Card containing progress information
        dbc.Card([
            dbc.CardHeader([
                html.I(className=stage_icon, style={'marginRight': '10px'}),
                html.Span(f'Job: {job_id[:12]}...', style={'fontWeight': 'bold'}),
            ]),
            
            dbc.CardBody([
                # Stage indicator
                html.Div([
                    html.H6('Current Stage:', className='text-muted mb-2'),
                    html.H5(
                        initial_stage.replace('_', ' ').title(),
                        id=f'job-{job_id}-stage',
                        className='mb-3'
                    ),
                ]),
                
                # Progress bar
                html.Div([
                    dbc.Progress(
                        value=initial_progress,
                        id=f'job-{job_id}-progress-bar',
                        color=progress_color,
                        striped=True,
                        animated=initial_progress < 100,
                        className='mb-3',
                        style={'height': '25px'}
                    ),
                    html.Div(
                        f'{initial_progress:.0f}%',
                        id=f'job-{job_id}-progress-text',
                        className='text-center text-muted',
                        style={'fontSize': '14px'}
                    ),
                ]),
                
                # Status message
                html.Div([
                    html.P(
                        initial_message,
                        id=f'job-{job_id}-message',
                        className='text-muted mb-3',
                        style={'fontSize': '14px'}
                    ),
                ]),
                
                # Action buttons
                html.Div([
                    dbc.Button(
                        [html.I(className='fas fa-times me-2'), 'Cancel Job'],
                        id=f'job-{job_id}-cancel-btn',
                        color='danger',
                        size='sm',
                        outline=True,
                        className='me-2',
                        disabled=initial_stage in ('completed', 'failed')
                    ),
                    dbc.Button(
                        [html.I(className='fas fa-eye me-2'), 'View Details'],
                        id=f'job-{job_id}-details-btn',
                        color='primary',
                        size='sm',
                        outline=True,
                        disabled=initial_stage not in ('completed', 'failed')
                    ),
                ], className='d-flex justify-content-start'),
            ]),
        ], className='mb-3'),
        
        # Alert for completion/errors
        html.Div(id=f'job-{job_id}-alert'),
        
        # Interval for fallback polling (if WebSocket disconnected)
        dcc.Interval(
            id=f'job-{job_id}-interval',
            interval=5000,  # 5 seconds
            disabled=True  # Disabled by default, enable if WS disconnected
        ),
    ], id=f'job-{job_id}-container')
    
    return component


def create_mini_job_progress(job_id: str, progress: float, stage: str) -> html.Div:
    """
    Create compact job progress indicator for job history.
    
    Args:
        job_id: Job identifier
        progress: Progress percentage
        stage: Current stage
        
    Returns:
        Compact progress component
    """
    color = get_progress_color(progress)
    icon = get_stage_icon(stage)
    
    return html.Div([
        html.I(className=icon, style={'marginRight': '8px', 'fontSize': '14px'}),
        dbc.Progress(
            value=progress,
            color=color,
            style={'height': '8px', 'width': '100px', 'display': 'inline-block'},
            className='align-middle'
        ),
        html.Span(
            f' {progress:.0f}%',
            style={'fontSize': '12px', 'marginLeft': '8px'}
        ),
    ], style={'display': 'inline-flex', 'alignItems': 'center'})

