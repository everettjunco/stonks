"""
Data preview component for displaying loaded data
"""

import pandas as pd
import plotly.graph_objs as go
from dash import html, dcc, dash_table
import dash_bootstrap_components as dbc
from typing import Union


def create_data_preview(data: pd.DataFrame) -> Union[dbc.Card, html.Div]:
    """
    Create data preview component with summary, tables, and charts.
    
    Args:
        data: DataFrame containing the loaded data
        
    Returns:
        Dash component with data preview
    """
    # Handle empty data
    if data is None or len(data) == 0:
        return dbc.Alert(
            [
                html.H5("No Data Available", className="alert-heading"),
                html.P("No data to preview. Please load data first."),
            ],
            color="warning",
            className="mt-4"
        )
    
    # Calculate summary statistics
    num_rows = len(data)
    num_columns = len(data.columns)
    
    # Try to find date column
    date_col = None
    for col in data.columns:
        if "date" in col.lower() or "time" in col.lower():
            date_col = col
            break
    
    # Get date range if available
    date_range_text = "N/A"
    if date_col and date_col in data.columns:
        try:
            min_date = pd.to_datetime(data[date_col]).min()
            max_date = pd.to_datetime(data[date_col]).max()
            date_range_text = f"{min_date.strftime('%Y-%m-%d')} to {max_date.strftime('%Y-%m-%d')}"
        except:
            date_range_text = "Unable to parse dates"
    
    # Create summary card
    summary_card = dbc.Card([
        dbc.CardHeader(html.H5("Data Summary")),
        dbc.CardBody([
            dbc.Row([
                dbc.Col([
                    html.P([html.Strong("Rows: "), f"{num_rows:,}"]),
                    html.P([html.Strong("Columns: "), f"{num_columns}"]),
                ], md=4),
                dbc.Col([
                    html.P([html.Strong("Date Range: "), date_range_text]),
                    html.P([html.Strong("Data Types: "), f"{len(data.dtypes.unique())} unique"]),
                ], md=4),
                dbc.Col([
                    html.P([html.Strong("Missing Values: "), f"{data.isnull().sum().sum():,}"]),
                    html.P([html.Strong("Memory Usage: "), f"{data.memory_usage(deep=True).sum() / 1024:.2f} KB"]),
                ], md=4),
            ])
        ])
    ], className="mb-4")
    
    # Create data tables for head and tail
    # Prepare data for display (convert to records)
    head_data = data.head(5).to_dict('records')
    tail_data = data.tail(5).to_dict('records')
    columns = [{"name": str(col), "id": str(col)} for col in data.columns]
    
    # Create tabs for head/tail
    data_tables = dbc.Card([
        dbc.CardHeader(html.H5("Data Sample")),
        dbc.CardBody([
            dbc.Tabs([
                dbc.Tab(
                    dash_table.DataTable(
                        data=head_data,
                        columns=columns,
                        style_table={'overflowX': 'auto'},
                        style_cell={
                            'textAlign': 'left',
                            'padding': '10px',
                            'minWidth': '100px',
                            'maxWidth': '180px',
                            'overflow': 'hidden',
                            'textOverflow': 'ellipsis',
                        },
                        style_header={
                            'backgroundColor': 'rgb(230, 230, 230)',
                            'fontWeight': 'bold'
                        }
                    ),
                    label="First 5 Rows",
                    tab_id="head"
                ),
                dbc.Tab(
                    dash_table.DataTable(
                        data=tail_data,
                        columns=columns,
                        style_table={'overflowX': 'auto'},
                        style_cell={
                            'textAlign': 'left',
                            'padding': '10px',
                            'minWidth': '100px',
                            'maxWidth': '180px',
                            'overflow': 'hidden',
                            'textOverflow': 'ellipsis',
                        },
                        style_header={
                            'backgroundColor': 'rgb(230, 230, 230)',
                            'fontWeight': 'bold'
                        }
                    ),
                    label="Last 5 Rows",
                    tab_id="tail"
                ),
            ])
        ])
    ], className="mb-4")
    
    # Create time series chart if close price column exists
    chart = None
    close_col = None
    for col in data.columns:
        if "close" in col.lower():
            close_col = col
            break
    
    if close_col and date_col:
        try:
            # Create plotly figure
            fig = go.Figure()
            
            fig.add_trace(go.Scatter(
                x=pd.to_datetime(data[date_col]),
                y=data[close_col],
                mode='lines',
                name='Close Price',
                line=dict(color='#007bff', width=2)
            ))
            
            fig.update_layout(
                title="Close Price Over Time",
                xaxis_title="Date",
                yaxis_title="Close Price",
                hovermode='x unified',
                template='plotly_white',
                height=400
            )
            
            chart = dbc.Card([
                dbc.CardHeader(html.H5("Time Series Visualization")),
                dbc.CardBody([
                    dcc.Graph(figure=fig)
                ])
            ], className="mb-4")
        except Exception as e:
            # If chart creation fails, create error message
            chart = dbc.Alert(
                f"Unable to create time series chart: {str(e)}",
                color="info",
                className="mb-4"
            )
    
    # Combine all components
    preview = html.Div([
        html.H4("Data Preview", className="mb-3"),
        summary_card,
        data_tables,
        chart if chart else html.Div(),
    ])
    
    return preview

