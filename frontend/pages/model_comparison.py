"""
Model Comparison Page

Allows users to compare multiple trained models side-by-side.
Includes metrics comparison, overlaid charts, and statistical significance tests.

Created for Sprint 15 using TDD/RGR methodology.
"""

from typing import List, Dict, Any, Tuple, Optional
from datetime import datetime
import dash_bootstrap_components as dbc
from dash import html, dcc
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from scipy import stats


def create_layout() -> dbc.Container:
    """
    Create the model comparison page layout.
    
    Returns:
        dbc.Container: The complete page layout
    """
    return dbc.Container([
        # Header
        dbc.Row([
            dbc.Col([
                html.H2([
                    html.I(className="bi bi-bar-chart-line-fill me-2"),
                    "Model Comparison"
                ], className="mb-0"),
                html.P(
                    "Compare multiple models side-by-side to find the best performer",
                    className="text-muted mb-0"
                )
            ])
        ], className="mb-4"),
        
        # Model Selection Card
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader([
                        html.I(className="bi bi-check2-square me-2"),
                        "Select Models to Compare"
                    ]),
                    dbc.CardBody([
                        dbc.Label("Choose 2-5 models for comparison:"),
                        dcc.Dropdown(
                            id='comparison-model-select',
                            placeholder="Select models...",
                            multi=True,
                            options=[],  # Will be populated by callback
                            className="mb-2"
                        ),
                        html.Small(
                            "Select at least 2 models to compare",
                            className="text-muted"
                        )
                    ])
                ], className="shadow-sm mb-4")
            ])
        ]),
        
        # Comparison Button
        dbc.Row([
            dbc.Col([
                dbc.Button([
                    html.I(className="bi bi-play-fill me-2"),
                    "Compare Models"
                ], id='run-comparison-btn', color="primary", size="lg", className="w-100")
            ], md=6, className="mx-auto mb-4")
        ]),
        
        # Metrics Comparison Table
        dbc.Row([
            dbc.Col([
                html.Div(id='comparison-table', children=[])
            ])
        ]),
        
        # Performance Ranking
        dbc.Row([
            dbc.Col([
                html.Div(id='ranking-table', children=[])
            ])
        ]),
        
        # Overlaid Predictions Chart
        dbc.Row([
            dbc.Col([
                html.Div(id='comparison-chart', children=[])
            ])
        ]),
        
        # Metrics Difference Chart
        dbc.Row([
            dbc.Col([
                html.Div(id='metrics-diff-chart', children=[])
            ])
        ]),
        
        # Statistical Significance Tests
        dbc.Row([
            dbc.Col([
                html.Div(id='statistical-tests', children=[])
            ])
        ]),
        
        # Export Button
        dbc.Row([
            dbc.Col([
                dbc.Button([
                    html.I(className="bi bi-download me-2"),
                    "Export Comparison Report"
                ], id='export-comparison', color="success", outline=True,
                   className="w-100", style={'display': 'none'})
            ], md=6, className="mx-auto mt-4")
        ]),
        
        # Hidden stores
        dcc.Store(id='comparison-data-store'),
        dcc.Download(id='comparison-download')
        
    ], fluid=True, className="py-4")


def create_comparison_table(models_data: List[Dict[str, Any]]) -> dbc.Card:
    """
    Create a side-by-side metrics comparison table.
    
    Args:
        models_data: List of model dictionaries with 'name' and 'metrics'
    
    Returns:
        dbc.Card: Card containing comparison table
    """
    if not models_data:
        return dbc.Card([
            dbc.CardBody([
                html.P("No models selected for comparison", className="text-muted text-center mb-0")
            ])
        ], className="shadow-sm mb-4")
    
    # Extract all unique metrics
    all_metrics = set()
    for model in models_data:
        if 'metrics' in model:
            all_metrics.update(model['metrics'].keys())
    
    all_metrics = sorted(list(all_metrics))
    
    # Build table header
    header_row = [html.Th("Metric")]
    for model in models_data:
        header_row.append(html.Th(model.get('name', model.get('id', 'Unknown'))))
    
    # Build table rows
    table_rows = []
    for metric in all_metrics:
        row_cells = [html.Td(metric.upper(), className="fw-bold")]
        
        # Get values for this metric across all models
        values = []
        for model in models_data:
            value = model.get('metrics', {}).get(metric, None)
            values.append(value)
        
        # Determine best value (highlight it)
        if all(v is not None for v in values):
            # For most metrics, lower is better except R²
            higher_is_better = metric.lower() in ['r2', 'r_squared', 'accuracy']
            best_value = max(values) if higher_is_better else min(values)
        else:
            best_value = None
        
        # Add cells for each model's value
        for value in values:
            if value is None:
                cell = html.Td("N/A", className="text-muted")
            else:
                formatted_value = f"{value:.4f}"
                cell_class = "fw-bold text-success" if value == best_value else ""
                cell = html.Td(formatted_value, className=cell_class)
            row_cells.append(cell)
        
        table_rows.append(html.Tr(row_cells))
    
    return dbc.Card([
        dbc.CardHeader([
            html.I(className="bi bi-table me-2"),
            "Metrics Comparison"
        ]),
        dbc.CardBody([
            dbc.Table([
                html.Thead(html.Tr(header_row)),
                html.Tbody(table_rows)
            ], striped=True, hover=True, responsive=True, className="mb-0")
        ])
    ], className="shadow-sm mb-4")


def create_overlaid_chart(models_predictions: List[Dict[str, Any]]) -> dbc.Card:
    """
    Create an overlaid predictions chart comparing multiple models.
    
    Args:
        models_predictions: List of dicts with 'name' and 'predictions' (DataFrame)
    
    Returns:
        dbc.Card: Card containing the overlaid chart
    """
    if not models_predictions:
        return dbc.Card([
            dbc.CardBody([
                html.P("No prediction data available", className="text-muted text-center mb-0")
            ])
        ], className="shadow-sm mb-4")
    
    fig = go.Figure()
    
    # Colors for different models
    colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']
    
    # Add actual values (only once, from first model)
    if models_predictions and 'predictions' in models_predictions[0]:
        df = models_predictions[0]['predictions']
        if 'date' in df.columns and 'actual' in df.columns:
            fig.add_trace(go.Scatter(
                x=df['date'],
                y=df['actual'],
                mode='lines',
                name='Actual',
                line=dict(color='black', width=2, dash='solid'),
                opacity=0.8
            ))
    
    # Add predicted values for each model
    for i, model_pred in enumerate(models_predictions):
        df = model_pred.get('predictions')
        if df is None or df.empty:
            continue
        
        model_name = model_pred.get('name', f'Model {i+1}')
        color = colors[i % len(colors)]
        
        if 'date' in df.columns and 'predicted' in df.columns:
            fig.add_trace(go.Scatter(
                x=df['date'],
                y=df['predicted'],
                mode='lines',
                name=f'{model_name} (Predicted)',
                line=dict(color=color, width=2, dash='dash'),
                opacity=0.7
            ))
    
    fig.update_layout(
        title="Predictions Comparison",
        xaxis_title="Date",
        yaxis_title="Value",
        hovermode='x unified',
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        ),
        height=500
    )
    
    return dbc.Card([
        dbc.CardHeader([
            html.I(className="bi bi-graph-up me-2"),
            "Predictions Overlay"
        ]),
        dbc.CardBody([
            dcc.Graph(figure=fig)
        ])
    ], className="shadow-sm mb-4")


def calculate_statistical_significance(
    errors1: np.ndarray,
    errors2: np.ndarray,
    alpha: float = 0.05
) -> Dict[str, Any]:
    """
    Calculate statistical significance between two models' errors using t-test.
    
    Args:
        errors1: Array of errors for model 1
        errors2: Array of errors for model 2
        alpha: Significance level (default 0.05)
    
    Returns:
        Dict with t_statistic, p_value, and significant flag
    """
    # Perform paired t-test
    t_statistic, p_value = stats.ttest_rel(errors1, errors2)
    
    return {
        't_statistic': float(t_statistic),
        'p_value': float(p_value),
        'significant': p_value < alpha,
        'alpha': alpha
    }


def rank_models_by_metric(
    models: List[Dict[str, Any]],
    metric: str,
    higher_is_better: bool = False
) -> List[Dict[str, Any]]:
    """
    Rank models by a specific metric.
    
    Args:
        models: List of model dictionaries
        metric: Metric name to rank by
        higher_is_better: True if higher values are better
    
    Returns:
        List of models sorted by metric
    """
    # Filter models that have the metric
    models_with_metric = [
        m for m in models 
        if 'metrics' in m and metric in m['metrics']
    ]
    
    # Sort
    sorted_models = sorted(
        models_with_metric,
        key=lambda m: m['metrics'][metric],
        reverse=higher_is_better
    )
    
    return sorted_models


def create_ranking_table(models: List[Dict[str, Any]], metric: str = 'r2') -> dbc.Card:
    """
    Create a performance ranking table.
    
    Args:
        models: List of model dictionaries
        metric: Metric to rank by (default 'r2')
    
    Returns:
        dbc.Card: Card containing ranking table
    """
    if not models:
        return html.Div()
    
    # Determine if higher is better for this metric
    higher_is_better = metric.lower() in ['r2', 'r_squared', 'accuracy']
    
    # Rank models
    ranked_models = rank_models_by_metric(models, metric, higher_is_better)
    
    if not ranked_models:
        return html.Div()
    
    # Build table rows
    table_rows = []
    for rank, model in enumerate(ranked_models, 1):
        # Badge for top 3
        if rank == 1:
            rank_badge = dbc.Badge("🥇 1st", color="warning", className="me-2")
        elif rank == 2:
            rank_badge = dbc.Badge("🥈 2nd", color="light", className="me-2", text_color="dark")
        elif rank == 3:
            rank_badge = dbc.Badge("🥉 3rd", color="secondary", className="me-2")
        else:
            rank_badge = dbc.Badge(f"#{rank}", color="secondary", className="me-2", outline=True)
        
        metric_value = model['metrics'].get(metric, 'N/A')
        formatted_value = f"{metric_value:.4f}" if isinstance(metric_value, (int, float)) else metric_value
        
        table_rows.append(html.Tr([
            html.Td(rank_badge),
            html.Td(model.get('name', model.get('id', 'Unknown'))),
            html.Td(formatted_value, className="fw-bold")
        ]))
    
    return dbc.Card([
        dbc.CardHeader([
            html.I(className="bi bi-trophy-fill me-2"),
            f"Performance Ranking (by {metric.upper()})"
        ]),
        dbc.CardBody([
            dbc.Table([
                html.Thead(html.Tr([
                    html.Th("Rank"),
                    html.Th("Model"),
                    html.Th(metric.upper())
                ])),
                html.Tbody(table_rows)
            ], striped=True, hover=True, responsive=True, className="mb-0")
        ])
    ], className="shadow-sm mb-4")


def create_statistical_tests_display(test_results: Dict[str, Any]) -> dbc.Card:
    """
    Create display for statistical significance tests.
    
    Args:
        test_results: Dictionary with test results
    
    Returns:
        dbc.Card: Card displaying test results
    """
    p_value = test_results.get('p_value', None)
    significant = test_results.get('significant', False)
    alpha = test_results.get('alpha', 0.05)
    
    if significant:
        alert_color = "success"
        message = f"The difference in performance is statistically significant (p = {p_value:.4f} < {alpha})"
        icon = "bi-check-circle-fill"
    else:
        alert_color = "warning"
        message = f"No significant difference found (p = {p_value:.4f} ≥ {alpha})"
        icon = "bi-info-circle-fill"
    
    return dbc.Card([
        dbc.CardHeader([
            html.I(className="bi bi-calculator me-2"),
            "Statistical Significance Test"
        ]),
        dbc.CardBody([
            dbc.Alert([
                html.I(className=f"{icon} me-2"),
                message
            ], color=alert_color),
            html.P([
                html.Strong("T-statistic: "),
                f"{test_results.get('t_statistic', 0):.4f}"
            ], className="mb-1"),
            html.P([
                html.Strong("P-value: "),
                f"{p_value:.4f}"
            ], className="mb-1"),
            html.Small(
                "A p-value < 0.05 indicates statistically significant difference in performance",
                className="text-muted"
            )
        ])
    ], className="shadow-sm mb-4")


def create_metrics_difference_chart(models: List[Dict[str, Any]]) -> dbc.Card:
    """
    Create a chart showing differences in metrics across models.
    
    Args:
        models: List of model dictionaries
    
    Returns:
        dbc.Card: Card containing the difference chart
    """
    if not models or len(models) < 2:
        return html.Div()
    
    # Get all metrics
    all_metrics = set()
    for model in models:
        if 'metrics' in model:
            all_metrics.update(model['metrics'].keys())
    
    metrics_list = sorted(list(all_metrics))
    
    # Create grouped bar chart
    fig = go.Figure()
    
    colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']
    
    for i, model in enumerate(models):
        values = []
        for metric in metrics_list:
            values.append(model.get('metrics', {}).get(metric, 0))
        
        fig.add_trace(go.Bar(
            name=model.get('name', f'Model {i+1}'),
            x=metrics_list,
            y=values,
            marker_color=colors[i % len(colors)]
        ))
    
    fig.update_layout(
        title="Metrics Comparison",
        xaxis_title="Metric",
        yaxis_title="Value",
        barmode='group',
        height=400
    )
    
    return dbc.Card([
        dbc.CardHeader([
            html.I(className="bi bi-bar-chart-fill me-2"),
            "Metrics Breakdown"
        ]),
        dbc.CardBody([
            dcc.Graph(figure=fig)
        ])
    ], className="shadow-sm mb-4")


def validate_model_selection(selected_models: List[str]) -> Tuple[bool, Optional[str]]:
    """
    Validate model selection for comparison.
    
    Args:
        selected_models: List of selected model IDs
    
    Returns:
        Tuple[bool, Optional[str]]: (is_valid, error_message)
    """
    if not selected_models or len(selected_models) == 0:
        return False, "Please select at least 2 models for comparison"
    
    if len(selected_models) < 2:
        return False, "Please select at least 2 models to compare"
    
    if len(selected_models) > 5:
        return False, "Maximum 5 models can be compared at once"
    
    return True, None


def export_comparison_report(comparison_data: Dict[str, Any]) -> str:
    """
    Export comparison results as HTML report.
    
    Args:
        comparison_data: Dictionary containing comparison data
    
    Returns:
        str: HTML report string
    """
    models = comparison_data.get('models', [])
    stats_tests = comparison_data.get('statistical_tests', {})
    
    # Build HTML report
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Model Comparison Report</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 40px; }}
            h1 {{ color: #333; border-bottom: 3px solid #007bff; padding-bottom: 10px; }}
            h2 {{ color: #555; margin-top: 30px; }}
            table {{ border-collapse: collapse; width: 100%; margin: 20px 0; }}
            th, td {{ border: 1px solid #ddd; padding: 12px; text-align: left; }}
            th {{ background-color: #007bff; color: white; }}
            tr:nth-child(even) {{ background-color: #f2f2f2; }}
            .best {{ background-color: #d4edda; font-weight: bold; }}
            .footer {{ margin-top: 40px; color: #888; font-size: 12px; }}
        </style>
    </head>
    <body>
        <h1>Model Comparison Report</h1>
        <p>Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        
        <h2>Models Compared</h2>
        <ul>
    """
    
    for model in models:
        html_content += f"<li>{model.get('name', model.get('id', 'Unknown'))}</li>\n"
    
    html_content += """
        </ul>
        
        <h2>Metrics Comparison</h2>
        <table>
            <tr>
                <th>Metric</th>
    """
    
    for model in models:
        html_content += f"<th>{model.get('name', 'Model')}</th>\n"
    
    html_content += "</tr>\n"
    
    # Add metric rows
    if models:
        all_metrics = set()
        for model in models:
            if 'metrics' in model:
                all_metrics.update(model['metrics'].keys())
        
        for metric in sorted(all_metrics):
            html_content += f"<tr><td><strong>{metric.upper()}</strong></td>"
            for model in models:
                value = model.get('metrics', {}).get(metric, 'N/A')
                formatted = f"{value:.4f}" if isinstance(value, (int, float)) else value
                html_content += f"<td>{formatted}</td>"
            html_content += "</tr>\n"
    
    html_content += """
        </table>
        
        <div class="footer">
            <p>Stonks ML Platform - Model Comparison Report</p>
        </div>
    </body>
    </html>
    """
    
    return html_content

