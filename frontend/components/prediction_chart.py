"""
Prediction vs Actual Chart Component

Creates interactive Plotly charts comparing predictions with actual values.
"""

import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from typing import Optional, Tuple
from datetime import datetime


def calculate_correlation(actual: np.ndarray, predicted: np.ndarray) -> float:
    """
    Calculate Pearson correlation coefficient between actual and predicted values.
    
    Args:
        actual: Actual values
        predicted: Predicted values
        
    Returns:
        Correlation coefficient between -1 and 1
    """
    if len(actual) == 0 or len(predicted) == 0:
        return 0.0
    
    # Convert to numpy arrays if needed
    actual = np.array(actual)
    predicted = np.array(predicted)
    
    # Remove NaN values
    mask = ~(np.isnan(actual) | np.isnan(predicted))
    actual = actual[mask]
    predicted = predicted[mask]
    
    if len(actual) < 2:
        return 0.0
    
    # Calculate Pearson correlation
    correlation_matrix = np.corrcoef(actual, predicted)
    correlation = correlation_matrix[0, 1]
    
    return float(correlation)


def filter_by_date_range(
    data: pd.DataFrame,
    start_date: datetime,
    end_date: datetime
) -> pd.DataFrame:
    """
    Filter DataFrame by date range.
    
    Args:
        data: DataFrame with 'date' column
        start_date: Start date (inclusive)
        end_date: End date (inclusive)
        
    Returns:
        Filtered DataFrame
    """
    mask = (data['date'] >= start_date) & (data['date'] <= end_date)
    return data[mask].copy()


def create_prediction_chart(
    data: pd.DataFrame,
    actual_color: str = '#2E86AB',
    predicted_color: str = '#A23B72',
    show_confidence_interval: bool = False,
    height: int = 500
) -> go.Figure:
    """
    Create interactive Plotly chart comparing predictions with actual values.
    
    Args:
        data: DataFrame with columns ['date', 'actual', 'predicted']
              Optional: ['predicted_lower', 'predicted_upper'] for confidence intervals
        actual_color: Color for actual values line
        predicted_color: Color for predicted values line
        show_confidence_interval: Whether to show confidence interval (if available)
        height: Chart height in pixels
        
    Returns:
        Plotly Figure object
    """
    # Handle empty data
    if data is None or len(data) == 0:
        fig = go.Figure()
        fig.add_annotation(
            text="No data available",
            xref="paper",
            yref="paper",
            x=0.5,
            y=0.5,
            showarrow=False,
            font=dict(size=16, color="gray")
        )
        fig.update_layout(
            height=height,
            autosize=True,
            template="plotly_white"
        )
        return fig
    
    # Calculate correlation
    if 'actual' in data.columns and 'predicted' in data.columns:
        corr = calculate_correlation(data['actual'].values, data['predicted'].values)
    else:
        corr = 0.0
    
    # Create figure
    fig = go.Figure()
    
    # Add actual values trace
    if 'actual' in data.columns:
        fig.add_trace(go.Scatter(
            x=data['date'],
            y=data['actual'],
            mode='lines',
            name='Actual',
            line=dict(color=actual_color, width=2),
            hovertemplate='<b>Actual</b><br>Date: %{x}<br>Value: %{y:.2f}<extra></extra>'
        ))
    
    # Add predicted values trace
    if 'predicted' in data.columns:
        fig.add_trace(go.Scatter(
            x=data['date'],
            y=data['predicted'],
            mode='lines',
            name='Predicted',
            line=dict(color=predicted_color, width=2, dash='dash'),
            hovertemplate='<b>Predicted</b><br>Date: %{x}<br>Value: %{y:.2f}<extra></extra>'
        ))
    
    # Add confidence interval if requested and available
    if show_confidence_interval and 'predicted_lower' in data.columns and 'predicted_upper' in data.columns:
        # Upper bound
        fig.add_trace(go.Scatter(
            x=data['date'],
            y=data['predicted_upper'],
            mode='lines',
            name='Upper CI',
            line=dict(width=0),
            showlegend=False,
            hoverinfo='skip'
        ))
        
        # Lower bound with fill
        fig.add_trace(go.Scatter(
            x=data['date'],
            y=data['predicted_lower'],
            mode='lines',
            name='95% Confidence Interval',
            line=dict(width=0),
            fillcolor='rgba(162, 59, 114, 0.2)',
            fill='tonexty',
            hovertemplate='<b>95% CI</b><br>Lower: %{y:.2f}<extra></extra>'
        ))
    
    # Update layout
    title_text = f'Predictions vs Actual Values<br><sub>Correlation: {corr:.4f}</sub>'
    
    fig.update_layout(
        title=dict(
            text=title_text,
            x=0.5,
            xanchor='center',
            font=dict(size=18)
        ),
        xaxis=dict(
            title='Date',
            rangeslider=dict(visible=True),
            type='date'
        ),
        yaxis=dict(
            title='Value',
            gridcolor='lightgray'
        ),
        hovermode='x unified',
        template='plotly_white',
        height=height,
        autosize=True,
        legend=dict(
            orientation='h',
            yanchor='bottom',
            y=1.02,
            xanchor='right',
            x=1
        ),
        margin=dict(l=60, r=40, t=80, b=60)
    )
    
    return fig


def create_residuals_chart(
    data: pd.DataFrame,
    color: str = '#F18F01',
    height: int = 400
) -> go.Figure:
    """
    Create residuals chart (actual - predicted).
    
    Args:
        data: DataFrame with columns ['date', 'actual', 'predicted']
              or ['date', 'residual']
        color: Color for residuals line
        height: Chart height in pixels
        
    Returns:
        Plotly Figure object with residuals over time and histogram
    """
    # Handle empty data
    if data is None or len(data) == 0:
        fig = go.Figure()
        fig.add_annotation(
            text="No data available",
            xref="paper",
            yref="paper",
            x=0.5,
            y=0.5,
            showarrow=False,
            font=dict(size=16, color="gray")
        )
        return fig
    
    # Calculate residuals if not present
    if 'residual' not in data.columns:
        if 'actual' in data.columns and 'predicted' in data.columns:
            residuals = data['actual'] - data['predicted']
        else:
            # Can't calculate residuals
            return go.Figure()
    else:
        residuals = data['residual']
    
    # Create subplots: residuals over time and histogram
    fig = make_subplots(
        rows=1,
        cols=2,
        subplot_titles=('Residuals Over Time', 'Residual Distribution'),
        column_widths=[0.7, 0.3],
        horizontal_spacing=0.12
    )
    
    # Residuals over time
    fig.add_trace(
        go.Scatter(
            x=data['date'],
            y=residuals,
            mode='lines+markers',
            name='Residuals',
            line=dict(color=color, width=1),
            marker=dict(size=4, color=color),
            hovertemplate='<b>Residual</b><br>Date: %{x}<br>Value: %{y:.2f}<extra></extra>'
        ),
        row=1,
        col=1
    )
    
    # Add zero line
    fig.add_hline(
        y=0,
        line_dash="dash",
        line_color="gray",
        opacity=0.5,
        row=1,
        col=1
    )
    
    # Residuals histogram
    fig.add_trace(
        go.Histogram(
            y=residuals,
            name='Distribution',
            marker=dict(color=color),
            nbinsy=30,
            showlegend=False,
            hovertemplate='<b>Count</b>: %{x}<br><b>Residual</b>: %{y:.2f}<extra></extra>'
        ),
        row=1,
        col=2
    )
    
    # Calculate statistics
    mean_residual = residuals.mean()
    std_residual = residuals.std()
    
    # Update layout
    fig.update_layout(
        title=dict(
            text=f'Residual Analysis<br><sub>Mean: {mean_residual:.4f}, Std: {std_residual:.4f}</sub>',
            x=0.5,
            xanchor='center',
            font=dict(size=16)
        ),
        template='plotly_white',
        height=height,
        autosize=True,
        showlegend=False,
        margin=dict(l=60, r=40, t=80, b=60)
    )
    
    # Update axes
    fig.update_xaxes(title_text="Date", row=1, col=1)
    fig.update_yaxes(title_text="Residual", row=1, col=1, gridcolor='lightgray')
    fig.update_xaxes(title_text="Count", row=1, col=2)
    fig.update_yaxes(title_text="Residual", row=1, col=2, gridcolor='lightgray')
    
    return fig


def create_scatter_comparison(
    data: pd.DataFrame,
    color: str = '#6A4C93',
    height: int = 500
) -> go.Figure:
    """
    Create scatter plot of predicted vs actual values.
    
    Args:
        data: DataFrame with columns ['actual', 'predicted']
        color: Color for scatter points
        height: Chart height in pixels
        
    Returns:
        Plotly Figure object
    """
    # Handle empty data
    if data is None or len(data) == 0 or 'actual' not in data.columns or 'predicted' not in data.columns:
        fig = go.Figure()
        fig.add_annotation(
            text="No data available",
            xref="paper",
            yref="paper",
            x=0.5,
            y=0.5,
            showarrow=False,
            font=dict(size=16, color="gray")
        )
        return fig
    
    # Calculate correlation
    corr = calculate_correlation(data['actual'].values, data['predicted'].values)
    
    # Create figure
    fig = go.Figure()
    
    # Add scatter plot
    fig.add_trace(go.Scatter(
        x=data['actual'],
        y=data['predicted'],
        mode='markers',
        name='Predictions',
        marker=dict(
            color=color,
            size=6,
            opacity=0.6,
            line=dict(width=0.5, color='white')
        ),
        hovertemplate='<b>Actual</b>: %{x:.2f}<br><b>Predicted</b>: %{y:.2f}<extra></extra>'
    ))
    
    # Add perfect prediction line (y=x)
    min_val = min(data['actual'].min(), data['predicted'].min())
    max_val = max(data['actual'].max(), data['predicted'].max())
    
    fig.add_trace(go.Scatter(
        x=[min_val, max_val],
        y=[min_val, max_val],
        mode='lines',
        name='Perfect Prediction',
        line=dict(color='gray', dash='dash', width=2),
        hoverinfo='skip'
    ))
    
    # Update layout
    fig.update_layout(
        title=dict(
            text=f'Predicted vs Actual Scatter<br><sub>Correlation: {corr:.4f}</sub>',
            x=0.5,
            xanchor='center',
            font=dict(size=18)
        ),
        xaxis=dict(
            title='Actual Values',
            gridcolor='lightgray'
        ),
        yaxis=dict(
            title='Predicted Values',
            gridcolor='lightgray',
            scaleanchor='x',
            scaleratio=1
        ),
        hovermode='closest',
        template='plotly_white',
        height=height,
        autosize=True,
        legend=dict(
            orientation='h',
            yanchor='bottom',
            y=1.02,
            xanchor='right',
            x=1
        ),
        margin=dict(l=60, r=40, t=80, b=60)
    )
    
    return fig

