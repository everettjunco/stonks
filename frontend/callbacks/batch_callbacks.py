"""
Batch Predictions Callbacks

Handles all callback logic for the batch predictions page.

Created for Sprint 15 using TDD/RGR methodology.
"""

from typing import List, Dict, Any, Optional, Tuple
import base64
import io
from datetime import datetime
from dash import html, callback, Input, Output, State, no_update
from dash.exceptions import PreventUpdate
import dash_bootstrap_components as dbc
import pandas as pd

from frontend.pages.batch_predictions import (
    parse_ticker_list,
    validate_batch_request,
    create_progress_component,
    create_results_table
)


def parse_upload(contents: Optional[str], filename: Optional[str]) -> Tuple[List[str], str]:
    """
    Parse uploaded CSV file and extract ticker symbols.
    
    Args:
        contents: Base64 encoded file contents
        filename: Name of uploaded file
    
    Returns:
        Tuple[List[str], str]: (list of tickers, status message)
    
    Raises:
        PreventUpdate: If no content provided
    """
    if contents is None:
        raise PreventUpdate
    
    try:
        # Decode the base64 content
        content_type, content_string = contents.split(',')
        decoded = base64.b64decode(content_string).decode('utf-8')
        
        # Parse tickers from CSV
        tickers = parse_ticker_list(decoded, source='csv')
        
        if not tickers:
            return [], "⚠️ No valid ticker symbols found in file"
        
        status_msg = f"✅ Successfully loaded {len(tickers)} ticker(s) from {filename}"
        return tickers, status_msg
        
    except Exception as e:
        return [], f"❌ Error parsing file: {str(e)}"


@callback(
    Output('batch-tickers-store', 'data'),
    Input('batch-upload', 'contents'),
    Input('batch-ticker-input', 'value'),
    State('input-method-tabs', 'active_tab'),
    State('batch-upload', 'filename')
)
def update_ticker_store(
    upload_contents: Optional[str],
    manual_text: Optional[str],
    active_tab: str,
    filename: Optional[str]
) -> List[str]:
    """
    Update ticker store based on active input method.
    
    Args:
        upload_contents: Uploaded CSV contents
        manual_text: Manual textarea input
        active_tab: Active tab ID ('csv-tab' or 'manual-tab')
        filename: Uploaded filename
    
    Returns:
        List[str]: List of ticker symbols
    """
    if active_tab == 'csv-tab' and upload_contents:
        tickers, _ = parse_upload(upload_contents, filename)
        return tickers
    elif active_tab == 'manual-tab' and manual_text:
        return parse_ticker_list(manual_text, source='text')
    
    return []


@callback(
    Output('upload-status', 'children'),
    Input('batch-upload', 'contents'),
    State('batch-upload', 'filename')
)
def update_upload_status(contents: Optional[str], filename: Optional[str]) -> str:
    """
    Update upload status message.
    
    Args:
        contents: Uploaded file contents
        filename: Uploaded filename
    
    Returns:
        str: Status message
    """
    if contents is None:
        raise PreventUpdate
    
    _, status_msg = parse_upload(contents, filename)
    return status_msg


@callback(
    Output('batch-model-select', 'options')
)
def load_available_models() -> List[Dict[str, str]]:
    """
    Load available trained models for the dropdown.
    
    Returns:
        List[Dict[str, str]]: Dropdown options for models
    """
    # TODO: Integrate with actual ModelService API
    # For now, return sample models
    # In production, this would call:
    # from frontend.api.services.model_service import ModelService
    # models = ModelService().list_models()
    
    sample_models = [
        {
            'label': 'LSTM - AAPL (2023-11-01) - R²: 0.85',
            'value': 'model-lstm-aapl-001'
        },
        {
            'label': 'Random Forest - MSFT (2023-11-15) - R²: 0.82',
            'value': 'model-rf-msft-001'
        },
        {
            'label': 'ARIMA - GOOGL (2023-10-20) - R²: 0.78',
            'value': 'model-arima-googl-001'
        }
    ]
    
    return sample_models


@callback(
    Output('batch-progress', 'children'),
    Output('batch-results-store', 'data'),
    Output('download-batch-results', 'style'),
    Input('run-batch-btn', 'n_clicks'),
    State('batch-tickers-store', 'data'),
    State('batch-model-select', 'value'),
    State('batch-start-date', 'date'),
    State('batch-end-date', 'date'),
    prevent_initial_call=True
)
def run_batch_predictions(
    n_clicks: Optional[int],
    tickers: Optional[List[str]],
    model_id: Optional[str],
    start_date: Optional[str],
    end_date: Optional[str]
) -> Tuple[Any, Optional[List[Dict]], Dict[str, str]]:
    """
    Execute batch predictions for multiple tickers.
    
    Args:
        n_clicks: Number of button clicks
        tickers: List of ticker symbols
        model_id: Selected model ID
        start_date: Prediction start date
        end_date: Prediction end date
    
    Returns:
        Tuple: (progress_component, results_data, download_button_style)
    """
    if not n_clicks:
        raise PreventUpdate
    
    # Build request
    request = {
        'tickers': tickers or [],
        'model_id': model_id,
        'start_date': start_date,
        'end_date': end_date
    }
    
    # Validate request
    is_valid, error_msg = validate_batch_request(request)
    
    if not is_valid:
        error_alert = dbc.Alert([
            html.I(className="bi bi-exclamation-triangle-fill me-2"),
            error_msg
        ], color="danger", className="mb-0")
        return error_alert, None, {'display': 'none'}
    
    # TODO: Integrate with actual PredictionService API
    # For now, simulate batch prediction
    # In production, this would call:
    # from frontend.api.services.prediction_service import PredictionService
    # result = PredictionService().batch_predict(request)
    
    # Simulate processing
    progress = create_progress_component(
        current=0,
        total=len(tickers),
        current_ticker="Initializing..."
    )
    
    # Simulate results (in production, this would come from WebSocket updates)
    results = []
    for ticker in tickers:
        results.append({
            'ticker': ticker,
            'status': 'queued',
            'predictions': None,
            'error': None
        })
    
    return progress, results, {'display': 'none'}


@callback(
    Output('batch-progress', 'children', allow_duplicate=True),
    Input('batch-results-store', 'data'),
    prevent_initial_call=True
)
def update_batch_progress(progress_data: Optional[Dict[str, Any]]) -> Any:
    """
    Update batch progress display based on WebSocket updates.
    
    Args:
        progress_data: Progress information from WebSocket
    
    Returns:
        Progress component
    """
    if not progress_data:
        raise PreventUpdate
    
    # Check if it's progress data or results data
    if isinstance(progress_data, dict) and 'current' in progress_data:
        return create_progress_component(
            current=progress_data['current'],
            total=progress_data['total'],
            current_ticker=progress_data.get('current_ticker', 'Processing...')
        )
    
    raise PreventUpdate


@callback(
    Output('batch-results', 'children'),
    Output('download-batch-results', 'style', allow_duplicate=True),
    Input('batch-results-store', 'data'),
    prevent_initial_call=True
)
def display_batch_results(
    results_data: Optional[List[Dict[str, Any]]]
) -> Tuple[Any, Dict[str, str]]:
    """
    Display batch prediction results in a table.
    
    Args:
        results_data: List of prediction results
    
    Returns:
        Tuple: (results_component, download_button_style)
    """
    if not results_data:
        return [], {'display': 'none'}
    
    # Check if all results are complete
    all_complete = all(
        result['status'] in ['success', 'failed'] 
        for result in results_data
    )
    
    if not all_complete:
        # Still processing
        return [], {'display': 'none'}
    
    # Create results table
    results_table = create_results_table(results_data)
    
    # Show download button
    download_style = {'display': 'block'}
    
    return results_table, download_style


@callback(
    Output('batch-download', 'data'),
    Input('download-batch-results', 'n_clicks'),
    State('batch-results-store', 'data'),
    prevent_initial_call=True
)
def download_batch_results(
    n_clicks: Optional[int],
    results_data: Optional[List[Dict[str, Any]]]
) -> Dict[str, str]:
    """
    Download batch results as CSV.
    
    Args:
        n_clicks: Number of button clicks
        results_data: Batch results data
    
    Returns:
        Dict: Download data for dcc.Download
    """
    if not n_clicks:
        raise PreventUpdate
    
    if not results_data:
        raise PreventUpdate
    
    # Convert results to DataFrame
    df = pd.DataFrame(results_data)
    
    # Generate filename with timestamp
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"batch_predictions_{timestamp}.csv"
    
    # Convert to CSV
    csv_string = df.to_csv(index=False)
    
    return {
        'content': csv_string,
        'filename': filename
    }


# Register all callbacks
def register_batch_callbacks(app):
    """
    Register all batch prediction callbacks with the app.
    
    This is a convenience function for explicit registration if needed.
    Note: Callbacks using @callback decorator are auto-registered.
    
    Args:
        app: Dash application instance
    """
    # Callbacks are already registered via @callback decorator
    # This function is kept for consistency and future extensibility
    pass

