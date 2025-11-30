"""
Pipeline Execution Page

Real-time tracking of model training pipeline execution.
Shows progress, current stage, logs, and provides cancel functionality.
"""

from dash import html, dcc
import dash_bootstrap_components as dbc


def create_layout() -> html.Div:
    """
    Create the pipeline execution page layout.
    
    Returns:
        Dash HTML Div component containing the page layout
    """
    return dbc.Container([
        # Header
        dbc.Row([
            dbc.Col([
                html.H2([
                    html.I(className='fas fa-cogs me-3'),
                    'Pipeline Execution'
                ], className='mb-3'),
                html.P(
                    'Track your model training pipeline in real-time. '
                    'Monitor progress through each stage from data loading to model evaluation.',
                    className='text-muted mb-4'
                )
            ])
        ]),
        
        # Overall Progress Card
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader([
                        html.I(className='fas fa-tasks me-2'),
                        html.Strong('Overall Progress')
                    ]),
                    dbc.CardBody([
                        # Main progress bar
                        html.Div([
                            html.Div([
                                html.H3(
                                    '0%',
                                    id='overall-progress-percent',
                                    className='mb-2 text-center'
                                ),
                                dbc.Progress(
                                    id='overall-progress-bar',
                                    value=0,
                                    max=100,
                                    striped=True,
                                    animated=True,
                                    color='success',
                                    className='mb-3',
                                    style={'height': '30px'}
                                )
                            ]),
                            
                            # Time information
                            html.Div([
                                dbc.Row([
                                    dbc.Col([
                                        html.Small('Elapsed: ', className='text-muted'),
                                        html.Span('0:00:00', id='time-elapsed')
                                    ], width=6),
                                    dbc.Col([
                                        html.Small('ETA: ', className='text-muted'),
                                        html.Span('Calculating...', id='time-eta')
                                    ], width=6)
                                ], className='text-center')
                            ])
                        ])
                    ])
                ], className='mb-4')
            ])
        ]),
        
        # Current Stage Card
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader([
                        html.I(className='fas fa-play-circle me-2'),
                        html.Strong('Current Stage')
                    ]),
                    dbc.CardBody([
                        html.Div(id='current-stage-display', children=[
                            html.H4([
                                html.I(className='fas fa-spinner fa-spin me-2'),
                                'Initializing...'
                            ], className='text-center text-muted')
                        ])
                    ])
                ], className='mb-4')
            ])
        ]),
        
        # Stage Progress Cards (5 stages)
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader(html.Strong('Pipeline Stages')),
                    dbc.CardBody([
                        # Stage 1: Data Loading
                        create_stage_indicator(
                            '1',
                            'Data Loading',
                            'fas fa-database',
                            '0-20%',
                            'stage-1'
                        ),
                        html.Hr(),
                        
                        # Stage 2: Preprocessing
                        create_stage_indicator(
                            '2',
                            'Preprocessing',
                            'fas fa-filter',
                            '20-40%',
                            'stage-2'
                        ),
                        html.Hr(),
                        
                        # Stage 3: Feature Engineering
                        create_stage_indicator(
                            '3',
                            'Feature Engineering',
                            'fas fa-project-diagram',
                            '40-60%',
                            'stage-3'
                        ),
                        html.Hr(),
                        
                        # Stage 4: Model Training
                        create_stage_indicator(
                            '4',
                            'Model Training',
                            'fas fa-brain',
                            '60-85%',
                            'stage-4'
                        ),
                        html.Hr(),
                        
                        # Stage 5: Evaluation
                        create_stage_indicator(
                            '5',
                            'Evaluation',
                            'fas fa-chart-line',
                            '85-100%',
                            'stage-5'
                        )
                    ])
                ], className='mb-4')
            ])
        ]),
        
        # Log Viewer Card
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader([
                        html.I(className='fas fa-terminal me-2'),
                        html.Strong('Execution Logs'),
                        dbc.Button(
                            [html.I(className='fas fa-download me-2'), 'Download Logs'],
                            id='download-logs-btn',
                            color='secondary',
                            size='sm',
                            outline=True,
                            className='float-end'
                        )
                    ]),
                    dbc.CardBody([
                        html.Div(
                            id='log-viewer',
                            children=[
                                html.P('Waiting for pipeline to start...', className='text-muted')
                            ],
                            style={
                                'height': '300px',
                                'overflowY': 'auto',
                                'backgroundColor': '#f8f9fa',
                                'padding': '15px',
                                'fontFamily': 'monospace',
                                'fontSize': '12px',
                                'border': '1px solid #dee2e6',
                                'borderRadius': '4px'
                            }
                        )
                    ])
                ], className='mb-4')
            ])
        ]),
        
        # Action Buttons
        dbc.Row([
            dbc.Col([
                dbc.ButtonGroup([
                    dbc.Button(
                        [html.I(className='fas fa-stop me-2'), 'Cancel Pipeline'],
                        id='cancel-pipeline-btn',
                        color='danger',
                        outline=True,
                        disabled=False
                    ),
                    dbc.Button(
                        [html.I(className='fas fa-eye me-2'), 'View Results'],
                        id='view-results-btn',
                        color='success',
                        disabled=True,  # Enabled when complete
                        href='/results'
                    )
                ], className='w-100')
            ])
        ]),
        
        # Status message container
        dbc.Row([
            dbc.Col([
                html.Div(id='pipeline-execution-status', className='mt-3')
            ])
        ]),
        
        # Hidden stores for state management
        dcc.Store(id='pipeline-state', data={
            'job_id': None,
            'status': 'idle',
            'progress': 0,
            'current_stage': None,
            'start_time': None,
            'logs': []
        }),
        
        # Interval for polling (fallback if WebSocket fails)
        dcc.Interval(
            id='pipeline-poll-interval',
            interval=2000,  # 2 seconds
            n_intervals=0,
            disabled=True  # Enabled when pipeline starts
        )
        
    ], fluid=True, className='py-4')


def create_stage_indicator(
    stage_num: str,
    stage_name: str,
    icon_class: str,
    progress_range: str,
    stage_id: str
) -> html.Div:
    """
    Create a stage progress indicator.
    
    Args:
        stage_num: Stage number (1-5)
        stage_name: Name of the stage
        icon_class: Font Awesome icon class
        progress_range: Progress percentage range (e.g., "0-20%")
        stage_id: HTML element ID for the stage
        
    Returns:
        Div containing the stage indicator
    """
    return html.Div([
        dbc.Row([
            dbc.Col([
                html.Div([
                    html.I(
                        className=f'{icon_class} fa-2x',
                        id=f'{stage_id}-icon',
                        style={'color': '#6c757d'}  # Gray by default
                    )
                ], className='text-center')
            ], width=2),
            dbc.Col([
                html.Div([
                    html.H6([
                        html.Span(f'Stage {stage_num}: ', className='text-muted'),
                        html.Strong(stage_name)
                    ], className='mb-1'),
                    html.Small(progress_range, className='text-muted'),
                    dbc.Progress(
                        id=f'{stage_id}-progress',
                        value=0,
                        max=100,
                        size='sm',
                        className='mt-2'
                    )
                ])
            ], width=8),
            dbc.Col([
                html.Div([
                    html.I(
                        className='fas fa-circle',
                        id=f'{stage_id}-status',
                        style={'color': '#6c757d'}  # Gray = not started
                    )
                ], className='text-center mt-2')
            ], width=2)
        ], align='center')
    ], id=stage_id, className='mb-2')

