"""
Batch Predictions Page

Allows users to run predictions on multiple tickers simultaneously.
Supports CSV upload or manual ticker entry.

Created for Sprint 15 using TDD/RGR methodology.
"""

from datetime import date, timedelta
from typing import List, Tuple, Dict, Any, Optional
import dash_bootstrap_components as dbc
from dash import html, dcc
import io
import base64


def create_layout() -> dbc.Container:
    """
    Create the batch predictions page layout.
    
    Returns:
        dbc.Container: The complete page layout
    """
    return dbc.Container([
        # Header
        dbc.Row([
            dbc.Col([
                html.H2([
                    html.I(className="bi bi-lightning-charge-fill me-2"),
                    "Batch Predictions"
                ], className="mb-0"),
                html.P(
                    "Run predictions on multiple tickers simultaneously",
                    className="text-muted mb-0"
                )
            ])
        ], className="mb-4"),
        
        # Instructions Card
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.H5([
                            html.I(className="bi bi-info-circle-fill me-2"),
                            "How to Use"
                        ]),
                        html.Ul([
                            html.Li("Upload a CSV file with ticker symbols, or"),
                            html.Li("Manually enter tickers (one per line) in the text area below"),
                            html.Li("Select a trained model to use for predictions"),
                            html.Li("Choose the prediction date range"),
                            html.Li("Click 'Run Batch Predictions' to start")
                        ], className="mb-0")
                    ])
                ], className="shadow-sm mb-4")
            ])
        ]),
        
        # Input Method Selection
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader([
                        html.I(className="bi bi-upload me-2"),
                        "Step 1: Input Tickers"
                    ]),
                    dbc.CardBody([
                        # Tab selection for input method
                        dbc.Tabs([
                            # CSV Upload Tab
                            dbc.Tab([
                                dcc.Upload(
                                    id='batch-upload',
                                    children=dbc.Button([
                                        html.I(className="bi bi-cloud-upload me-2"),
                                        "Upload CSV File"
                                    ], color="primary", outline=True, className="w-100"),
                                    multiple=False,
                                    accept='.csv',
                                    className="mb-3"
                                ),
                                html.Div(id='upload-status', className="text-muted")
                            ], label="Upload CSV", tab_id="csv-tab"),
                            
                            # Manual Entry Tab
                            dbc.Tab([
                                dbc.Textarea(
                                    id='batch-ticker-input',
                                    placeholder="Enter ticker symbols, one per line:\n\nAAPL\nMSFT\nGOOGL\nTSLA",
                                    rows=8,
                                    className="mb-2"
                                ),
                                html.Small(
                                    "Enter one ticker symbol per line",
                                    className="text-muted"
                                )
                            ], label="Manual Entry", tab_id="manual-tab")
                        ], id='input-method-tabs', active_tab='manual-tab')
                    ])
                ], className="shadow-sm mb-4")
            ])
        ]),
        
        # Model & Date Selection
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader([
                        html.I(className="bi bi-gear-fill me-2"),
                        "Step 2: Configure Prediction"
                    ]),
                    dbc.CardBody([
                        dbc.Row([
                            # Model Selection
                            dbc.Col([
                                dbc.Label([
                                    html.I(className="bi bi-cpu me-2"),
                                    "Select Model"
                                ]),
                                dcc.Dropdown(
                                    id='batch-model-select',
                                    placeholder="Choose a trained model...",
                                    options=[],  # Will be populated by callback
                                    className="mb-3"
                                )
                            ], md=6),
                            
                            # Date Range
                            dbc.Col([
                                dbc.Label([
                                    html.I(className="bi bi-calendar-range me-2"),
                                    "Prediction Date Range"
                                ]),
                                dbc.Row([
                                    dbc.Col([
                                        dbc.Label("Start Date", size="sm"),
                                        dcc.DatePickerSingle(
                                            id='batch-start-date',
                                            date=date.today() - timedelta(days=30),
                                            display_format='YYYY-MM-DD',
                                            className="mb-2"
                                        )
                                    ], md=6),
                                    dbc.Col([
                                        dbc.Label("End Date", size="sm"),
                                        dcc.DatePickerSingle(
                                            id='batch-end-date',
                                            date=date.today(),
                                            display_format='YYYY-MM-DD',
                                            className="mb-2"
                                        )
                                    ], md=6)
                                ])
                            ], md=6)
                        ])
                    ])
                ], className="shadow-sm mb-4")
            ])
        ]),
        
        # Run Button
        dbc.Row([
            dbc.Col([
                dbc.Button([
                    html.I(className="bi bi-play-fill me-2"),
                    "Run Batch Predictions"
                ], id='run-batch-btn', color="success", size="lg", className="w-100")
            ], md=6, className="mx-auto mb-4")
        ]),
        
        # Progress Section
        dbc.Row([
            dbc.Col([
                html.Div(id='batch-progress', children=[
                    # Will be populated when batch starts
                ])
            ])
        ]),
        
        # Results Section
        dbc.Row([
            dbc.Col([
                html.Div(id='batch-results', children=[
                    # Will be populated when batch completes
                ])
            ])
        ]),
        
        # Download Button (initially hidden)
        dbc.Row([
            dbc.Col([
                dbc.Button([
                    html.I(className="bi bi-download me-2"),
                    "Download Results"
                ], id='download-batch-results', color="primary", outline=True, 
                   className="w-100", style={'display': 'none'})
            ], md=6, className="mx-auto mt-3")
        ]),
        
        # Hidden stores for state management
        dcc.Store(id='batch-tickers-store'),
        dcc.Store(id='batch-results-store'),
        dcc.Download(id='batch-download')
        
    ], fluid=True, className="py-4")


def parse_ticker_list(content: str, source: str = 'text') -> List[str]:
    """
    Parse a list of ticker symbols from various input formats.
    
    Args:
        content: The input content (CSV string or newline-separated text)
        source: The source type ('csv' or 'text')
    
    Returns:
        List[str]: Cleaned list of unique ticker symbols
    """
    if not content or not content.strip():
        return []
    
    tickers = []
    
    if source == 'csv':
        # Handle CSV format (comma-separated)
        lines = content.strip().split('\n')
        for line in lines:
            # Split by comma and clean each ticker
            line_tickers = [t.strip().upper() for t in line.split(',') if t.strip()]
            tickers.extend(line_tickers)
    else:
        # Handle text format (newline-separated)
        lines = content.strip().split('\n')
        tickers = [line.strip().upper() for line in lines if line.strip()]
    
    # Remove duplicates while preserving order
    seen = set()
    unique_tickers = []
    for ticker in tickers:
        if ticker not in seen:
            seen.add(ticker)
            unique_tickers.append(ticker)
    
    return unique_tickers


def validate_batch_request(request: Dict[str, Any]) -> Tuple[bool, Optional[str]]:
    """
    Validate a batch prediction request.
    
    Args:
        request: Dictionary containing batch request parameters
            - tickers: List of ticker symbols
            - model_id: ID of the model to use
            - start_date: Start date string
            - end_date: End date string
    
    Returns:
        Tuple[bool, Optional[str]]: (is_valid, error_message)
    """
    # Check tickers
    if not request.get('tickers') or len(request['tickers']) == 0:
        return False, "Please provide at least one ticker symbol"
    
    # Check model
    if not request.get('model_id'):
        return False, "Please select a model for predictions"
    
    # Check dates
    start_date = request.get('start_date')
    end_date = request.get('end_date')
    
    if not start_date or not end_date:
        return False, "Please provide both start and end dates"
    
    # Validate date order
    try:
        from datetime import datetime
        start = datetime.fromisoformat(str(start_date))
        end = datetime.fromisoformat(str(end_date))
        
        if end <= start:
            return False, "End date must be after start date"
    except (ValueError, TypeError):
        return False, "Invalid date format"
    
    return True, None


def create_progress_component(current: int, total: int, current_ticker: str) -> dbc.Card:
    """
    Create a progress indicator component for batch processing.
    
    Args:
        current: Current ticker number being processed
        total: Total number of tickers
        current_ticker: The ticker symbol currently being processed
    
    Returns:
        dbc.Card: Progress indicator card
    """
    percentage = int((current / total) * 100) if total > 0 else 0
    
    return dbc.Card([
        dbc.CardHeader([
            html.I(className="bi bi-hourglass-split me-2"),
            "Processing Batch Predictions"
        ]),
        dbc.CardBody([
            html.H5(f"Processing: {current_ticker}", className="text-primary mb-3"),
            dbc.Progress(
                value=percentage,
                label=f"{current}/{total} ({percentage}%)",
                className="mb-2",
                style={"height": "30px"}
            ),
            html.P(
                f"Completed {current} of {total} tickers",
                className="text-muted mb-0"
            )
        ])
    ], className="shadow-sm mb-4")


def create_results_table(results: List[Dict[str, Any]]) -> dbc.Card:
    """
    Create a results table showing batch prediction outcomes.
    
    Args:
        results: List of prediction results, each containing:
            - ticker: Symbol
            - status: 'success' or 'failed'
            - predictions: Number of predictions (if success)
            - error: Error message (if failed)
    
    Returns:
        dbc.Card: Results table card
    """
    table_rows = []
    
    for result in results:
        status_badge = dbc.Badge(
            result['status'].upper(),
            color="success" if result['status'] == 'success' else "danger",
            className="me-2"
        )
        
        table_rows.append(html.Tr([
            html.Td(result['ticker']),
            html.Td(status_badge),
            html.Td(result.get('predictions', '-')),
            html.Td(result.get('error', '-'), className="text-muted small")
        ]))
    
    return dbc.Card([
        dbc.CardHeader([
            html.I(className="bi bi-table me-2"),
            "Batch Results"
        ]),
        dbc.CardBody([
            dbc.Table([
                html.Thead(html.Tr([
                    html.Th("Ticker"),
                    html.Th("Status"),
                    html.Th("Predictions"),
                    html.Th("Details")
                ])),
                html.Tbody(table_rows)
            ], striped=True, hover=True, responsive=True)
        ])
    ], className="shadow-sm")

