"""
Results Callbacks

Handles all callbacks for the results overview page.
"""

from dash import Input, Output, State, callback, no_update
from dash.exceptions import PreventUpdate
import pandas as pd
import json
from typing import Dict, Any, Optional

from frontend.components import (
    create_prediction_chart,
    create_residuals_chart,
    create_scatter_comparison,
    create_metrics_cards
)
from frontend.pages.results import create_model_info_card, create_action_buttons
from frontend.utils import (
    export_predictions_csv,
    export_predictions_json,
    export_results_report
)


# Sample data for testing (will be replaced with actual API calls)
def get_sample_results_data() -> Dict[str, Any]:
    """Get sample results data for testing"""
    import numpy as np
    
    dates = pd.date_range(start='2024-01-01', periods=100, freq='D')
    np.random.seed(42)
    actual = np.cumsum(np.random.randn(100)) + 100
    predicted = actual + np.random.randn(100) * 2
    
    return {
        'model_info': {
            'model_id': 'model_123',
            'model_type': 'LSTM',
            'ticker': 'AAPL',
            'date_range': '2024-01-01 to 2024-04-09',
            'training_duration': '5m 23s',
            'config': {
                'epochs': 50,
                'batch_size': 32,
                'units': 64
            }
        },
        'metrics': {
            'mae': 5.23,
            'rmse': 7.84,
            'mape': 12.5,
            'r2': 0.87
        },
        'predictions': pd.DataFrame({
            'date': dates,
            'actual': actual,
            'predicted': predicted
        })
    }


@callback(
    [
        Output('model-info-container', 'children'),
        Output('action-buttons-container', 'children'),
        Output('metrics-dashboard-container', 'children'),
        Output('predictions-chart', 'figure'),
        Output('residuals-chart', 'figure'),
        Output('scatter-chart', 'figure'),
        Output('insights-container', 'children'),
        Output('results-store', 'data')
    ],
    Input('results-store', 'data'),
    prevent_initial_call=False
)
def load_results_data(stored_data: Optional[Dict]) -> tuple:
    """
    Load and display results data.
    
    This callback would normally fetch data from the backend API using a job_id.
    For now, it uses sample data.
    
    Args:
        stored_data: Data from results-store (job_id or results data)
        
    Returns:
        Tuple of components and data
    """
    # TODO: Replace with actual API call
    # if stored_data and 'job_id' in stored_data:
    #     results = fetch_results_from_api(stored_data['job_id'])
    # else:
    #     results = get_sample_results_data()
    
    results = get_sample_results_data()
    
    # Create model info card
    model_info = create_model_info_card(results['model_info'])
    
    # Create action buttons
    action_buttons = create_action_buttons()
    
    # Create metrics dashboard
    metrics_dashboard = create_metrics_cards(results['metrics'])
    
    # Create charts
    predictions_fig = create_prediction_chart(results['predictions'])
    residuals_fig = create_residuals_chart(results['predictions'])
    scatter_fig = create_scatter_comparison(results['predictions'])
    
    # Generate insights
    insights = generate_insights(results['metrics'], results['predictions'])
    
    # Store results for other callbacks
    store_data = {
        'model_info': results['model_info'],
        'metrics': results['metrics'],
        'predictions': results['predictions'].to_dict('records')
    }
    
    return (
        model_info,
        action_buttons,
        metrics_dashboard,
        predictions_fig,
        residuals_fig,
        scatter_fig,
        insights,
        store_data
    )


@callback(
    Output('config-collapse', 'is_open'),
    Input('toggle-config-collapse', 'n_clicks'),
    State('config-collapse', 'is_open'),
    prevent_initial_call=True
)
def toggle_config(n_clicks: int, is_open: bool) -> bool:
    """Toggle configuration collapse"""
    if n_clicks:
        return not is_open
    return is_open


@callback(
    Output('download-predictions-data', 'data'),
    Input('download-predictions-btn', 'n_clicks'),
    State('results-store', 'data'),
    prevent_initial_call=True
)
def download_predictions(n_clicks: int, results_data: Optional[Dict]) -> Optional[Dict]:
    """
    Download predictions as CSV.
    
    Args:
        n_clicks: Button clicks
        results_data: Stored results data
        
    Returns:
        Download data dict or None
    """
    if not n_clicks or not results_data:
        raise PreventUpdate
    
    # Reconstruct DataFrame from stored data
    predictions_df = pd.DataFrame(results_data['predictions'])
    
    # Export to CSV
    download_data = export_predictions_csv(predictions_df)
    
    return download_data


@callback(
    Output('download-report-data', 'data'),
    Input('download-report-btn', 'n_clicks'),
    State('results-store', 'data'),
    prevent_initial_call=True
)
def download_report(n_clicks: int, results_data: Optional[Dict]) -> Optional[Dict]:
    """
    Download complete results report as HTML.
    
    Args:
        n_clicks: Button clicks
        results_data: Stored results data
        
    Returns:
        Download data dict or None
    """
    if not n_clicks or not results_data:
        raise PreventUpdate
    
    # Reconstruct data
    predictions_df = pd.DataFrame(results_data['predictions'])
    
    # Recreate charts
    predictions_chart = create_prediction_chart(predictions_df)
    residuals_chart = create_residuals_chart(predictions_df)
    scatter_chart = create_scatter_comparison(predictions_df)
    
    # Export report
    download_data = export_results_report(
        model_info=results_data['model_info'],
        metrics=results_data['metrics'],
        predictions_chart=predictions_chart,
        residuals_chart=residuals_chart,
        scatter_chart=scatter_chart
    )
    
    return download_data


def generate_insights(metrics: Dict[str, float], predictions: pd.DataFrame) -> list:
    """
    Generate insights and recommendations based on metrics.
    
    Args:
        metrics: Performance metrics
        predictions: Predictions DataFrame
        
    Returns:
        List of Dash components with insights
    """
    from dash import html
    import dash_bootstrap_components as dbc
    
    insights = []
    
    # R² Score insight
    r2 = metrics.get('r2', 0)
    if r2 >= 0.90:
        insights.append(
            dbc.Alert([
                html.I(className='bi bi-check-circle-fill me-2'),
                html.Strong('Excellent Model Performance: '),
                f'R² score of {r2:.4f} indicates excellent fit. The model explains over 90% of the variance in the data.'
            ], color='success', className='mb-2')
        )
    elif r2 >= 0.70:
        insights.append(
            dbc.Alert([
                html.I(className='bi bi-info-circle-fill me-2'),
                html.Strong('Good Model Performance: '),
                f'R² score of {r2:.4f} indicates good fit. Consider fine-tuning hyperparameters for potential improvement.'
            ], color='info', className='mb-2')
        )
    else:
        insights.append(
            dbc.Alert([
                html.I(className='bi bi-exclamation-triangle-fill me-2'),
                html.Strong('Room for Improvement: '),
                f'R² score of {r2:.4f} suggests the model could be improved. Consider trying different model types or adding more features.'
            ], color='warning', className='mb-2')
        )
    
    # MAPE insight
    mape = metrics.get('mape', 0)
    if mape <= 10:
        insights.append(
            dbc.Alert([
                html.I(className='bi bi-star-fill me-2'),
                html.Strong('High Accuracy: '),
                f'MAPE of {mape:.2f}% indicates highly accurate predictions (< 10% error on average).'
            ], color='success', className='mb-2')
        )
    elif mape > 25:
        insights.append(
            dbc.Alert([
                html.I(className='bi bi-exclamation-circle-fill me-2'),
                html.Strong('High Error Rate: '),
                f'MAPE of {mape:.2f}% is relatively high. Review feature engineering and data quality.'
            ], color='warning', className='mb-2')
        )
    
    # Residuals pattern insight
    if 'residual' in predictions.columns or ('actual' in predictions.columns and 'predicted' in predictions.columns):
        if 'residual' not in predictions.columns:
            residuals = predictions['actual'] - predictions['predicted']
        else:
            residuals = predictions['residual']
        
        # Check for bias (mean should be close to 0)
        mean_residual = residuals.mean()
        if abs(mean_residual) > 2:
            insights.append(
                dbc.Alert([
                    html.I(className='bi bi-info-circle-fill me-2'),
                    html.Strong('Residual Bias Detected: '),
                    f'Mean residual of {mean_residual:.2f} suggests systematic bias. Model tends to {"over" if mean_residual < 0 else "under"}predict.'
                ], color='info', className='mb-2')
            )
    
    # General recommendations
    insights.append(
        dbc.Alert([
            html.I(className='bi bi-lightbulb-fill me-2'),
            html.Strong('Next Steps: '),
            html.Ul([
                html.Li('Use this model for predictions on new data'),
                html.Li('Monitor performance on live data'),
                html.Li('Retrain periodically with fresh data'),
                html.Li('Consider ensemble methods for improved accuracy')
            ], className='mb-0 mt-2')
        ], color='light', className='mb-2')
    )
    
    return insights


def register_callbacks(app):
    """
    Register all results callbacks with the app.
    
    This function is called from the main app initialization.
    
    Args:
        app: Dash app instance
    """
    # Callbacks are registered using @callback decorator
    # This function is for any additional setup if needed
    pass

