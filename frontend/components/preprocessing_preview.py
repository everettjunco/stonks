"""
Preprocessing Preview Component

Shows a comparison between raw and preprocessed data including:
- Shape changes (rows, columns)
- Memory usage comparison
- Data type changes
- Missing values comparison
- Before/after data samples
- Distribution comparisons
"""

import pandas as pd
import numpy as np
import dash_bootstrap_components as dbc
from dash import dcc, html, dash_table
import plotly.graph_objects as go
from plotly.subplots import make_subplots


def format_bytes(bytes_value):
    """
    Format bytes into human-readable format.
    
    Args:
        bytes_value: Number of bytes
        
    Returns:
        str: Formatted string (e.g., "1.5 MB")
    """
    for unit in ['B', 'KB', 'MB', 'GB']:
        if bytes_value < 1024.0:
            return f"{bytes_value:.2f} {unit}"
        bytes_value /= 1024.0
    return f"{bytes_value:.2f} TB"


def calculate_shape_comparison(raw_df, processed_df):
    """
    Calculate shape differences between raw and processed data.
    
    Args:
        raw_df: Original DataFrame
        processed_df: Processed DataFrame
        
    Returns:
        dict: Shape comparison metrics
    """
    rows_before = len(raw_df)
    rows_after = len(processed_df)
    cols_before = len(raw_df.columns)
    cols_after = len(processed_df.columns)
    
    return {
        'raw_shape': raw_df.shape,
        'processed_shape': processed_df.shape,
        'rows_before': rows_before,
        'rows_after': rows_after,
        'columns_before': cols_before,
        'columns_after': cols_after,
        'rows_changed': rows_after - rows_before,
        'columns_changed': cols_after - cols_before
    }


def calculate_memory_comparison(raw_df, processed_df):
    """
    Calculate memory usage differences.
    
    Args:
        raw_df: Original DataFrame
        processed_df: Processed DataFrame
        
    Returns:
        dict: Memory comparison metrics
    """
    memory_before = raw_df.memory_usage(deep=True).sum()
    memory_after = processed_df.memory_usage(deep=True).sum()
    memory_saved = memory_before - memory_after
    memory_reduction_pct = (memory_saved / memory_before * 100) if memory_before > 0 else 0
    
    return {
        'memory_before': memory_before,
        'memory_after': memory_after,
        'memory_saved': memory_saved,
        'memory_reduction_pct': memory_reduction_pct,
        'memory_before_str': format_bytes(memory_before),
        'memory_after_str': format_bytes(memory_after),
        'memory_saved_str': format_bytes(memory_saved)
    }


def detect_numeric_columns(df):
    """
    Detect numeric columns in DataFrame.
    
    Args:
        df: DataFrame to analyze
        
    Returns:
        list: List of numeric column names
    """
    return df.select_dtypes(include=[np.number]).columns.tolist()


def create_summary_cards(shape_comp, memory_comp, raw_df, processed_df):
    """
    Create summary metric cards.
    
    Args:
        shape_comp: Shape comparison dict
        memory_comp: Memory comparison dict
        raw_df: Original DataFrame
        processed_df: Processed DataFrame
        
    Returns:
        dbc.Row: Row of summary cards
    """
    # Calculate missing values
    missing_before = raw_df.isnull().sum().sum()
    missing_after = processed_df.isnull().sum().sum()
    
    cards = dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H6("Rows", className="text-muted"),
                    html.H3(f"{shape_comp['rows_before']} → {shape_comp['rows_after']}"),
                    html.Small(
                        f"Change: {shape_comp['rows_changed']:+d}" if shape_comp['rows_changed'] != 0 else "No change",
                        className="text-success" if shape_comp['rows_changed'] >= 0 else "text-danger"
                    )
                ])
            ], className="text-center")
        ], md=3),
        
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H6("Columns", className="text-muted"),
                    html.H3(f"{shape_comp['columns_before']} → {shape_comp['columns_after']}"),
                    html.Small(
                        f"Change: {shape_comp['columns_changed']:+d}" if shape_comp['columns_changed'] != 0 else "No change",
                        className="text-success" if shape_comp['columns_changed'] >= 0 else "text-danger"
                    )
                ])
            ], className="text-center")
        ], md=3),
        
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H6("Memory Usage", className="text-muted"),
                    html.H3(f"{memory_comp['memory_after_str']}"),
                    html.Small(
                        f"Saved: {memory_comp['memory_saved_str']} ({memory_comp['memory_reduction_pct']:.1f}%)",
                        className="text-success" if memory_comp['memory_saved'] > 0 else "text-muted"
                    )
                ])
            ], className="text-center")
        ], md=3),
        
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H6("Missing Values", className="text-muted"),
                    html.H3(f"{missing_before} → {missing_after}"),
                    html.Small(
                        f"Removed: {missing_before - missing_after}" if missing_before > missing_after else "No change",
                        className="text-success" if missing_before > missing_after else "text-muted"
                    )
                ])
            ], className="text-center")
        ], md=3),
    ], className="mb-4")
    
    return cards


def create_dtype_comparison_table(raw_df, processed_df):
    """
    Create table showing dtype changes.
    
    Args:
        raw_df: Original DataFrame
        processed_df: Processed DataFrame
        
    Returns:
        dash_table.DataTable: Dtype comparison table
    """
    # Get common columns
    common_cols = set(raw_df.columns) & set(processed_df.columns)
    
    dtype_data = []
    for col in sorted(common_cols):
        dtype_data.append({
            'Column': col,
            'Before': str(raw_df[col].dtype),
            'After': str(processed_df[col].dtype),
            'Changed': '✓' if raw_df[col].dtype != processed_df[col].dtype else ''
        })
    
    return dash_table.DataTable(
        data=dtype_data,
        columns=[
            {'name': 'Column', 'id': 'Column'},
            {'name': 'Before', 'id': 'Before'},
            {'name': 'After', 'id': 'After'},
            {'name': 'Changed', 'id': 'Changed'}
        ],
        style_table={'overflowX': 'auto', 'maxHeight': '300px', 'overflowY': 'auto'},
        style_cell={'textAlign': 'left', 'padding': '8px'},
        style_header={'fontWeight': 'bold', 'backgroundColor': '#f8f9fa'},
        style_data_conditional=[
            {
                'if': {'filter_query': '{Changed} = "✓"'},
                'backgroundColor': '#d4edda',
            }
        ],
        page_size=10
    )


def create_sample_comparison(raw_df, processed_df):
    """
    Create before/after data sample tables.
    
    Args:
        raw_df: Original DataFrame
        processed_df: Processed DataFrame
        
    Returns:
        dbc.Tabs: Tabbed interface with head/tail comparisons
    """
    # Limit columns if too many
    max_cols = 8
    raw_sample = raw_df.iloc[:, :max_cols] if len(raw_df.columns) > max_cols else raw_df
    processed_sample = processed_df.iloc[:, :max_cols] if len(processed_df.columns) > max_cols else processed_df
    
    return dbc.Tabs([
        dbc.Tab([
            html.H6("Before (Raw Data)", className="mt-3 mb-2"),
            dash_table.DataTable(
                data=raw_sample.head().to_dict('records'),
                columns=[{'name': col, 'id': col} for col in raw_sample.columns],
                style_table={'overflowX': 'auto'},
                style_cell={'textAlign': 'left', 'padding': '8px', 'minWidth': '100px'},
                style_header={'fontWeight': 'bold', 'backgroundColor': '#f8f9fa'}
            ),
            html.H6("After (Processed Data)", className="mt-4 mb-2"),
            dash_table.DataTable(
                data=processed_sample.head().to_dict('records'),
                columns=[{'name': col, 'id': col} for col in processed_sample.columns],
                style_table={'overflowX': 'auto'},
                style_cell={'textAlign': 'left', 'padding': '8px', 'minWidth': '100px'},
                style_header={'fontWeight': 'bold', 'backgroundColor': '#f8f9fa'}
            )
        ], label="Head (First 5)"),
        
        dbc.Tab([
            html.H6("Before (Raw Data)", className="mt-3 mb-2"),
            dash_table.DataTable(
                data=raw_sample.tail().to_dict('records'),
                columns=[{'name': col, 'id': col} for col in raw_sample.columns],
                style_table={'overflowX': 'auto'},
                style_cell={'textAlign': 'left', 'padding': '8px', 'minWidth': '100px'},
                style_header={'fontWeight': 'bold', 'backgroundColor': '#f8f9fa'}
            ),
            html.H6("After (Processed Data)", className="mt-4 mb-2"),
            dash_table.DataTable(
                data=processed_sample.tail().to_dict('records'),
                columns=[{'name': col, 'id': col} for col in processed_sample.columns],
                style_table={'overflowX': 'auto'},
                style_cell={'textAlign': 'left', 'padding': '8px', 'minWidth': '100px'},
                style_header={'fontWeight': 'bold', 'backgroundColor': '#f8f9fa'}
            )
        ], label="Tail (Last 5)")
    ])


def create_distribution_comparison(raw_df, processed_df):
    """
    Create distribution comparison charts for numeric columns.
    
    Args:
        raw_df: Original DataFrame
        processed_df: Processed DataFrame
        
    Returns:
        dcc.Graph: Plotly figure with distribution comparisons
    """
    numeric_cols = detect_numeric_columns(raw_df)
    
    if len(numeric_cols) == 0:
        return html.Div("No numeric columns to visualize", className="text-muted")
    
    # Limit to first 3 numeric columns for clarity
    cols_to_plot = numeric_cols[:3]
    
    fig = make_subplots(
        rows=len(cols_to_plot),
        cols=2,
        subplot_titles=[f'{col} - Before' if i % 2 == 0 else f'{col} - After' 
                       for col in cols_to_plot for i in range(2)],
        vertical_spacing=0.1,
        horizontal_spacing=0.1
    )
    
    for idx, col in enumerate(cols_to_plot, 1):
        # Before histogram
        if col in raw_df.columns:
            fig.add_trace(
                go.Histogram(x=raw_df[col].dropna(), name=f'{col} Before', showlegend=False),
                row=idx, col=1
            )
        
        # After histogram
        if col in processed_df.columns:
            fig.add_trace(
                go.Histogram(x=processed_df[col].dropna(), name=f'{col} After', showlegend=False),
                row=idx, col=2
            )
    
    fig.update_layout(
        height=300 * len(cols_to_plot),
        title_text="Distribution Comparison (First 3 Numeric Columns)",
        showlegend=False
    )
    
    return dcc.Graph(figure=fig)


def create_preprocessing_preview(raw_df, processed_df):
    """
    Create comprehensive preprocessing preview component.
    
    Args:
        raw_df: Original DataFrame before preprocessing
        processed_df: Processed DataFrame after preprocessing
        
    Returns:
        dbc.Container: Preview component with comparisons
    """
    if processed_df.empty:
        return dbc.Alert(
            "Processed data is empty. Please check preprocessing configuration.",
            color="warning"
        )
    
    # Calculate comparisons
    shape_comp = calculate_shape_comparison(raw_df, processed_df)
    memory_comp = calculate_memory_comparison(raw_df, processed_df)
    
    return dbc.Container([
        html.H4("Preprocessing Preview", className="mb-3"),
        
        # Summary Cards
        create_summary_cards(shape_comp, memory_comp, raw_df, processed_df),
        
        # Data Type Changes
        dbc.Card([
            dbc.CardHeader(html.H5("Data Type Changes")),
            dbc.CardBody([
                create_dtype_comparison_table(raw_df, processed_df)
            ])
        ], className="mb-3"),
        
        # Data Samples
        dbc.Card([
            dbc.CardHeader(html.H5("Data Samples (Before vs After)")),
            dbc.CardBody([
                create_sample_comparison(raw_df, processed_df)
            ])
        ], className="mb-3"),
        
        # Distribution Comparison
        dbc.Card([
            dbc.CardHeader(html.H5("Distribution Comparison")),
            dbc.CardBody([
                create_distribution_comparison(raw_df, processed_df)
            ])
        ], className="mb-3"),
        
    ], fluid=True)

