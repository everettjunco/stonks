"""
Export Functionality Utilities

Handles exporting predictions, charts, and reports in various formats.
"""

import io
import json
import base64
from typing import Optional, Dict, Any
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime


def export_predictions_csv(
    predictions_data: pd.DataFrame,
    filename: Optional[str] = None
) -> Dict[str, str]:
    """
    Export predictions to CSV format for download.
    
    Args:
        predictions_data: DataFrame with predictions
        filename: Optional custom filename
        
    Returns:
        Dictionary with 'content' and 'filename' for dcc.Download
    """
    if filename is None:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'predictions_{timestamp}.csv'
    
    # Ensure .csv extension
    if not filename.endswith('.csv'):
        filename += '.csv'
    
    # Convert DataFrame to CSV
    csv_string = predictions_data.to_csv(index=False)
    
    return {
        'content': csv_string,
        'filename': filename
    }


def export_predictions_json(
    predictions_data: pd.DataFrame,
    filename: Optional[str] = None
) -> Dict[str, str]:
    """
    Export predictions to JSON format for download.
    
    Args:
        predictions_data: DataFrame with predictions
        filename: Optional custom filename
        
    Returns:
        Dictionary with 'content' and 'filename' for dcc.Download
    """
    if filename is None:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'predictions_{timestamp}.json'
    
    # Ensure .json extension
    if not filename.endswith('.json'):
        filename += '.json'
    
    # Convert DataFrame to JSON with proper date handling
    json_string = predictions_data.to_json(orient='records', date_format='iso', indent=2)
    
    return {
        'content': json_string,
        'filename': filename
    }


def export_chart_image(
    figure: go.Figure,
    filename: Optional[str] = None,
    format: str = 'png',
    width: int = 1200,
    height: int = 600,
    scale: float = 2.0
) -> Dict[str, Any]:
    """
    Export Plotly chart as image (PNG, JPEG, SVG, or PDF).
    
    Args:
        figure: Plotly Figure object
        filename: Optional custom filename
        format: Image format ('png', 'jpeg', 'svg', 'pdf')
        width: Image width in pixels
        height: Image height in pixels
        scale: Scale factor for resolution
        
    Returns:
        Dictionary with 'content' and 'filename' for dcc.Download
    """
    if filename is None:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'chart_{timestamp}.{format}'
    
    # Ensure correct extension
    if not filename.endswith(f'.{format}'):
        filename += f'.{format}'
    
    try:
        # Export figure to image bytes
        # Note: This requires kaleido package
        image_bytes = figure.to_image(
            format=format,
            width=width,
            height=height,
            scale=scale
        )
        
        # Encode as base64 for download
        if format in ['png', 'jpeg']:
            content = f"data:image/{format};base64,{base64.b64encode(image_bytes).decode()}"
        elif format == 'svg':
            content = image_bytes.decode('utf-8')
        else:  # pdf
            content = f"data:application/pdf;base64,{base64.b64encode(image_bytes).decode()}"
        
        return {
            'content': content,
            'filename': filename,
            'base64': True if format in ['png', 'jpeg', 'pdf'] else False
        }
    
    except Exception as e:
        # Fallback: Return error message
        return {
            'content': f"Error exporting chart: {str(e)}",
            'filename': 'error.txt'
        }


def export_chart_html(
    figure: go.Figure,
    filename: Optional[str] = None,
    include_plotlyjs: str = 'cdn',
    config: Optional[Dict] = None
) -> Dict[str, str]:
    """
    Export Plotly chart as standalone HTML file.
    
    Args:
        figure: Plotly Figure object
        filename: Optional custom filename
        include_plotlyjs: How to include plotly.js ('cdn', 'inline', or False)
        config: Optional plotly config dict
        
    Returns:
        Dictionary with 'content' and 'filename' for dcc.Download
    """
    if filename is None:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'chart_{timestamp}.html'
    
    # Ensure .html extension
    if not filename.endswith('.html'):
        filename += '.html'
    
    # Default config
    if config is None:
        config = {
            'displayModeBar': True,
            'displaylogo': False,
            'toImageButtonOptions': {
                'format': 'png',
                'filename': 'chart',
                'height': 600,
                'width': 1200,
                'scale': 2
            }
        }
    
    # Export to HTML
    html_string = figure.to_html(
        include_plotlyjs=include_plotlyjs,
        config=config,
        full_html=True
    )
    
    return {
        'content': html_string,
        'filename': filename
    }


def create_results_report_html(
    model_info: Dict[str, Any],
    metrics: Dict[str, float],
    predictions_chart: go.Figure,
    residuals_chart: go.Figure,
    scatter_chart: go.Figure
) -> str:
    """
    Create comprehensive HTML report with all results.
    
    Args:
        model_info: Model metadata dictionary
        metrics: Dictionary of performance metrics
        predictions_chart: Predictions vs actual chart
        residuals_chart: Residuals analysis chart
        scatter_chart: Scatter comparison chart
        
    Returns:
        HTML string for download
    """
    # Build metrics HTML
    metrics_html = '<div class="metrics-grid" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; margin: 20px 0;">\n'
    
    for metric_name, value in metrics.items():
        metrics_html += f'''
        <div class="metric-card" style="border: 1px solid #ddd; padding: 15px; border-radius: 8px; text-align: center;">
            <h4 style="color: #666; margin: 0; font-size: 14px;">{metric_name.upper()}</h4>
            <p style="font-size: 24px; font-weight: bold; margin: 10px 0; color: #333;">{value:.4f}</p>
        </div>
        '''
    
    metrics_html += '</div>\n'
    
    # Embed charts as HTML
    predictions_html = predictions_chart.to_html(include_plotlyjs='cdn', config={'displayModeBar': False}, div_id='predictions-chart')
    residuals_html = residuals_chart.to_html(include_plotlyjs=False, config={'displayModeBar': False}, div_id='residuals-chart')
    scatter_html = scatter_chart.to_html(include_plotlyjs=False, config={'displayModeBar': False}, div_id='scatter-chart')
    
    # Build complete HTML report
    html_template = f'''
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Model Training Results Report</title>
        <style>
            body {{
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
                max-width: 1200px;
                margin: 0 auto;
                padding: 20px;
                background-color: #f5f5f5;
            }}
            .header {{
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 40px;
                border-radius: 12px;
                margin-bottom: 30px;
                box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            }}
            .header h1 {{
                margin: 0 0 10px 0;
                font-size: 32px;
            }}
            .header p {{
                margin: 5px 0;
                opacity: 0.9;
            }}
            .section {{
                background: white;
                padding: 30px;
                margin-bottom: 20px;
                border-radius: 12px;
                box-shadow: 0 2px 4px rgba(0,0,0,0.05);
            }}
            .section h2 {{
                color: #333;
                border-bottom: 2px solid #667eea;
                padding-bottom: 10px;
                margin-top: 0;
            }}
            .info-grid {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
                gap: 15px;
                margin: 20px 0;
            }}
            .info-item {{
                display: flex;
                flex-direction: column;
            }}
            .info-label {{
                font-weight: bold;
                color: #666;
                font-size: 12px;
                text-transform: uppercase;
                margin-bottom: 5px;
            }}
            .info-value {{
                color: #333;
                font-size: 16px;
            }}
            .chart-container {{
                margin: 20px 0;
            }}
            .footer {{
                text-align: center;
                color: #666;
                padding: 20px;
                font-size: 14px;
            }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>📊 Model Training Results Report</h1>
            <p>Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        </div>
        
        <div class="section">
            <h2>Model Information</h2>
            <div class="info-grid">
                <div class="info-item">
                    <span class="info-label">Model ID</span>
                    <span class="info-value">{model_info.get('model_id', 'N/A')}</span>
                </div>
                <div class="info-item">
                    <span class="info-label">Model Type</span>
                    <span class="info-value">{model_info.get('model_type', 'N/A')}</span>
                </div>
                <div class="info-item">
                    <span class="info-label">Ticker</span>
                    <span class="info-value">{model_info.get('ticker', 'N/A')}</span>
                </div>
                <div class="info-item">
                    <span class="info-label">Date Range</span>
                    <span class="info-value">{model_info.get('date_range', 'N/A')}</span>
                </div>
                <div class="info-item">
                    <span class="info-label">Training Duration</span>
                    <span class="info-value">{model_info.get('training_duration', 'N/A')}</span>
                </div>
            </div>
        </div>
        
        <div class="section">
            <h2>Performance Metrics</h2>
            {metrics_html}
        </div>
        
        <div class="section">
            <h2>Predictions vs Actual Values</h2>
            <div class="chart-container">
                {predictions_html}
            </div>
        </div>
        
        <div class="section">
            <h2>Residual Analysis</h2>
            <div class="chart-container">
                {residuals_html}
            </div>
        </div>
        
        <div class="section">
            <h2>Scatter Comparison</h2>
            <div class="chart-container">
                {scatter_html}
            </div>
        </div>
        
        <div class="footer">
            <p>Generated by Stonks ML Stock Prediction Platform</p>
            <p>© {datetime.now().year} All rights reserved</p>
        </div>
    </body>
    </html>
    '''
    
    return html_template


def export_results_report(
    model_info: Dict[str, Any],
    metrics: Dict[str, float],
    predictions_chart: go.Figure,
    residuals_chart: go.Figure,
    scatter_chart: go.Figure,
    filename: Optional[str] = None
) -> Dict[str, str]:
    """
    Export complete results report as HTML.
    
    Args:
        model_info: Model metadata
        metrics: Performance metrics
        predictions_chart: Predictions chart
        residuals_chart: Residuals chart
        scatter_chart: Scatter chart
        filename: Optional custom filename
        
    Returns:
        Dictionary with 'content' and 'filename' for dcc.Download
    """
    if filename is None:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        model_id = model_info.get('model_id', 'model')
        filename = f'results_report_{model_id}_{timestamp}.html'
    
    # Ensure .html extension
    if not filename.endswith('.html'):
        filename += '.html'
    
    # Generate HTML report
    html_content = create_results_report_html(
        model_info,
        metrics,
        predictions_chart,
        residuals_chart,
        scatter_chart
    )
    
    return {
        'content': html_content,
        'filename': filename
    }


def export_metrics_json(
    metrics: Dict[str, float],
    model_info: Optional[Dict[str, Any]] = None,
    filename: Optional[str] = None
) -> Dict[str, str]:
    """
    Export metrics as JSON file.
    
    Args:
        metrics: Performance metrics
        model_info: Optional model metadata
        filename: Optional custom filename
        
    Returns:
        Dictionary with 'content' and 'filename' for dcc.Download
    """
    if filename is None:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'metrics_{timestamp}.json'
    
    # Ensure .json extension
    if not filename.endswith('.json'):
        filename += '.json'
    
    # Build export data
    export_data = {
        'timestamp': datetime.now().isoformat(),
        'metrics': metrics
    }
    
    if model_info:
        export_data['model_info'] = model_info
    
    # Convert to JSON
    json_string = json.dumps(export_data, indent=2)
    
    return {
        'content': json_string,
        'filename': filename
    }

