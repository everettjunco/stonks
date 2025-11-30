"""
EDA Callbacks

Handles all callbacks for the Exploratory Data Analysis page.
"""

from dash import Input, Output, State, callback, no_update, html, dcc
from dash.exceptions import PreventUpdate
import dash_bootstrap_components as dbc
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from typing import Dict, Any, Optional, List
from scipy import stats


# Sample data for testing
def get_sample_eda_data() -> pd.DataFrame:
    """Get sample data for EDA"""
    np.random.seed(42)
    dates = pd.date_range(start='2023-01-01', periods=365, freq='D')
    
    df = pd.DataFrame({
        'date': dates,
        'close': np.cumsum(np.random.randn(365)) + 100,
        'open': np.cumsum(np.random.randn(365)) + 98,
        'high': np.cumsum(np.random.randn(365)) + 102,
        'low': np.cumsum(np.random.randn(365)) + 96,
        'volume': np.random.randint(1000000, 10000000, 365)
    })
    
    # Add some technical indicators
    df['sma_20'] = df['close'].rolling(window=20).mean()
    df['rsi'] = 50 + np.random.randn(365) * 10  # Simplified RSI
    
    return df


@callback(
    Output('eda-data-source-input', 'children'),
    Input('eda-data-source', 'value')
)
def update_data_source_input(source: str):
    """Update input field based on selected data source"""
    if source == 'job':
        return dbc.Input(
            id='eda-job-id-input',
            type='text',
            placeholder='Enter Job ID...'
        )
    elif source == 'data':
        return dcc.Dropdown(
            id='eda-ticker-input',
            options=[
                {'label': 'AAPL', 'value': 'AAPL'},
                {'label': 'GOOGL', 'value': 'GOOGL'},
                {'label': 'MSFT', 'value': 'MSFT'}
            ],
            placeholder='Select ticker...'
        )
    elif source == 'upload':
        return dcc.Upload(
            id='eda-upload-data',
            children=html.Div([
                'Drag and Drop or ',
                html.A('Select CSV File')
            ]),
            style={
                'width': '100%',
                'height': '60px',
                'lineHeight': '60px',
                'borderWidth': '1px',
                'borderStyle': 'dashed',
                'borderRadius': '5px',
                'textAlign': 'center'
            }
        )
    
    return html.Div()


@callback(
    Output('eda-data-store', 'data'),
    Input('eda-load-data-btn', 'n_clicks'),
    State('eda-data-source', 'value'),
    prevent_initial_call=True
)
def load_eda_data(n_clicks: int, source: str) -> Dict:
    """Load data for EDA"""
    if not n_clicks:
        raise PreventUpdate
    
    # TODO: Implement actual data loading from different sources
    # For now, return sample data
    df = get_sample_eda_data()
    
    return {
        'data': df.to_dict('records'),
        'columns': df.columns.tolist(),
        'numeric_columns': df.select_dtypes(include=[np.number]).columns.tolist(),
        'date_columns': df.select_dtypes(include=['datetime64']).columns.tolist()
    }


@callback(
    [
        Output('eda-summary-stats-table', 'children'),
        Output('eda-dataset-info', 'children'),
        Output('eda-missing-values-heatmap', 'figure')
    ],
    Input('eda-data-store', 'data')
)
def update_data_overview(data: Optional[Dict]) -> tuple:
    """Update data overview tab"""
    if not data:
        return no_update, no_update, go.Figure()
    
    df = pd.DataFrame(data['data'])
    
    # Summary statistics table
    stats_df = df.describe().round(2)
    stats_table = dbc.Table.from_dataframe(
        stats_df,
        striped=True,
        bordered=True,
        hover=True,
        responsive=True,
        size='sm'
    )
    
    # Dataset info
    info_items = [
        html.P([html.Strong('Rows: '), f'{len(df):,}']),
        html.P([html.Strong('Columns: '), f'{len(df.columns)}']),
        html.P([html.Strong('Date Range: '), 
                f"{df['date'].min() if 'date' in df.columns else 'N/A'} to "
                f"{df['date'].max() if 'date' in df.columns else 'N/A'}"]),
        html.P([html.Strong('Memory Usage: '), f'{df.memory_usage(deep=True).sum() / 1024**2:.2f} MB'])
    ]
    
    # Missing values heatmap
    missing_data = df.isnull().sum()
    if missing_data.sum() > 0:
        fig = go.Figure(data=go.Bar(
            x=missing_data.index,
            y=missing_data.values,
            marker_color='indianred'
        ))
        fig.update_layout(
            title='Missing Values by Column',
            xaxis_title='Column',
            yaxis_title='Count',
            template='plotly_white',
            height=300
        )
    else:
        fig = go.Figure()
        fig.add_annotation(
            text='No missing values detected',
            xref='paper', yref='paper',
            x=0.5, y=0.5,
            showarrow=False,
            font=dict(size=16, color='green')
        )
        fig.update_layout(template='plotly_white', height=300)
    
    return stats_table, info_items, fig


@callback(
    [
        Output('eda-ts-filters', 'children'),
        Output('eda-time-series-chart', 'figure'),
        Output('eda-ts-decomposition', 'figure')
    ],
    Input('eda-data-store', 'data')
)
def update_time_series_tab(data: Optional[Dict]) -> tuple:
    """Update time series tab"""
    if not data:
        return no_update, go.Figure(), go.Figure()
    
    df = pd.DataFrame(data['data'])
    numeric_cols = data['numeric_columns']
    
    # Create filters
    from frontend.components import create_column_selector, create_aggregation_selector
    
    filters = [
        create_column_selector(
            available_columns=numeric_cols,
            selected_columns=numeric_cols[:3] if len(numeric_cols) > 3 else numeric_cols,
            id_prefix='eda-ts',
            label='Select Metrics'
        ),
        create_aggregation_selector(id_prefix='eda-ts', default_aggregation='none')
    ]
    
    # Time series chart
    fig_ts = go.Figure()
    
    for col in numeric_cols[:5]:  # Limit to first 5 columns
        if col in df.columns and col != 'date':
            fig_ts.add_trace(go.Scatter(
                x=df['date'] if 'date' in df.columns else df.index,
                y=df[col],
                mode='lines',
                name=col
            ))
    
    fig_ts.update_layout(
        title='Time Series',
        xaxis_title='Date',
        yaxis_title='Value',
        template='plotly_white',
        height=500,
        hovermode='x unified'
    )
    
    # Decomposition (simplified - would use statsmodels in production)
    fig_decomp = make_subplots(
        rows=3, cols=1,
        subplot_titles=('Trend', 'Seasonal', 'Residual'),
        vertical_spacing=0.1
    )
    
    if 'close' in df.columns:
        # Simple moving average as trend
        trend = df['close'].rolling(window=30, center=True).mean()
        seasonal = df['close'] - trend
        residual = df['close'] - trend - seasonal
        
        fig_decomp.add_trace(
            go.Scatter(x=df['date'] if 'date' in df.columns else df.index, 
                      y=trend, mode='lines', name='Trend'),
            row=1, col=1
        )
        
        fig_decomp.add_trace(
            go.Scatter(x=df['date'] if 'date' in df.columns else df.index,
                      y=seasonal, mode='lines', name='Seasonal'),
            row=2, col=1
        )
        
        fig_decomp.add_trace(
            go.Scatter(x=df['date'] if 'date' in df.columns else df.index,
                      y=residual, mode='lines', name='Residual'),
            row=3, col=1
        )
    
    fig_decomp.update_layout(
        height=600,
        template='plotly_white',
        showlegend=False
    )
    
    return filters, fig_ts, fig_decomp


@callback(
    [
        Output('eda-dist-column-selector', 'children'),
        Output('eda-histogram', 'figure'),
        Output('eda-box-plot', 'figure'),
        Output('eda-violin-plot', 'figure'),
        Output('eda-qq-plot', 'figure')
    ],
    Input('eda-data-store', 'data')
)
def update_distributions_tab(data: Optional[Dict]) -> tuple:
    """Update distributions tab"""
    if not data:
        return no_update, go.Figure(), go.Figure(), go.Figure(), go.Figure()
    
    df = pd.DataFrame(data['data'])
    numeric_cols = data['numeric_columns']
    
    # Column selector
    from frontend.components import create_column_selector
    
    selector = create_column_selector(
        available_columns=numeric_cols,
        selected_columns=[numeric_cols[0]] if numeric_cols else [],
        multi=False,
        id_prefix='eda-dist',
        label='Select Column'
    )
    
    # Default column
    col = numeric_cols[0] if numeric_cols else None
    
    if col and col in df.columns:
        # Histogram
        fig_hist = px.histogram(
            df, x=col, nbins=30,
            title=f'Distribution of {col}',
            template='plotly_white'
        )
        fig_hist.update_layout(height=400)
        
        # Box plot
        fig_box = px.box(
            df, y=col,
            title=f'Box Plot of {col}',
            template='plotly_white'
        )
        fig_box.update_layout(height=400)
        
        # Violin plot
        fig_violin = px.violin(
            df, y=col,
            box=True,
            title=f'Violin Plot of {col}',
            template='plotly_white'
        )
        fig_violin.update_layout(height=400)
        
        # Q-Q plot
        fig_qq = go.Figure()
        
        # Generate Q-Q data
        data_sorted = np.sort(df[col].dropna())
        theoretical_quantiles = stats.norm.ppf(np.linspace(0.01, 0.99, len(data_sorted)))
        
        fig_qq.add_trace(go.Scatter(
            x=theoretical_quantiles,
            y=data_sorted,
            mode='markers',
            name='Data',
            marker=dict(size=5)
        ))
        
        # Add reference line
        min_val = min(theoretical_quantiles.min(), data_sorted.min())
        max_val = max(theoretical_quantiles.max(), data_sorted.max())
        
        fig_qq.add_trace(go.Scatter(
            x=[min_val, max_val],
            y=[min_val, max_val],
            mode='lines',
            name='Normal',
            line=dict(color='red', dash='dash')
        ))
        
        fig_qq.update_layout(
            title=f'Q-Q Plot: {col}',
            xaxis_title='Theoretical Quantiles',
            yaxis_title='Sample Quantiles',
            template='plotly_white',
            height=400
        )
    else:
        fig_hist = fig_box = fig_violin = fig_qq = go.Figure()
    
    return selector, fig_hist, fig_box, fig_violin, fig_qq


@callback(
    [
        Output('eda-correlation-heatmap', 'figure'),
        Output('eda-top-correlations-table', 'children'),
        Output('eda-pair-plot-settings', 'children'),
        Output('eda-pair-plot', 'figure')
    ],
    Input('eda-data-store', 'data'),
    Input('eda-generate-pair-plot-btn', 'n_clicks')
)
def update_correlations_tab(data: Optional[Dict], n_clicks: int) -> tuple:
    """Update correlations tab"""
    if not data:
        return go.Figure(), html.Div(), html.Div(), go.Figure()
    
    df = pd.DataFrame(data['data'])
    numeric_cols = data['numeric_columns']
    
    # Calculate correlation matrix
    corr_df = df[numeric_cols].corr()
    
    # Correlation heatmap
    fig_heatmap = go.Figure(data=go.Heatmap(
        z=corr_df.values,
        x=corr_df.columns,
        y=corr_df.columns,
        colorscale='RdBu',
        zmid=0,
        text=corr_df.values.round(2),
        texttemplate='%{text}',
        textfont={"size": 10},
        colorbar=dict(title='Correlation')
    ))
    
    fig_heatmap.update_layout(
        title='Correlation Heatmap',
        template='plotly_white',
        height=600,
        xaxis={'side': 'bottom'}
    )
    
    # Top correlations table
    corr_pairs = []
    for i in range(len(corr_df.columns)):
        for j in range(i + 1, len(corr_df.columns)):
            corr_pairs.append({
                'Feature 1': corr_df.columns[i],
                'Feature 2': corr_df.columns[j],
                'Correlation': corr_df.iloc[i, j]
            })
    
    corr_pairs_df = pd.DataFrame(corr_pairs)
    corr_pairs_df = corr_pairs_df.reindex(
        corr_pairs_df['Correlation'].abs().sort_values(ascending=False).index
    ).head(10)
    
    top_corr_table = dbc.Table.from_dataframe(
        corr_pairs_df.round(4),
        striped=True,
        bordered=True,
        hover=True,
        responsive=True,
        size='sm'
    )
    
    # Pair plot settings
    from frontend.components import create_column_selector
    
    pair_plot_settings = create_column_selector(
        available_columns=numeric_cols,
        selected_columns=numeric_cols[:3] if len(numeric_cols) > 3 else numeric_cols,
        multi=True,
        id_prefix='eda-pair',
        label='Select Columns for Pair Plot'
    )
    
    # Pair plot (only generate on button click)
    if n_clicks:
        selected_cols = numeric_cols[:3] if len(numeric_cols) > 3 else numeric_cols
        fig_pair = px.scatter_matrix(
            df[selected_cols],
            dimensions=selected_cols,
            title='Pair Plot',
            height=800
        )
        fig_pair.update_traces(diagonal_visible=False)
        fig_pair.update_layout(template='plotly_white')
    else:
        fig_pair = go.Figure()
        fig_pair.add_annotation(
            text='Click "Generate Pair Plot" to create visualization',
            xref='paper', yref='paper',
            x=0.5, y=0.5,
            showarrow=False,
            font=dict(size=14, color='gray')
        )
        fig_pair.update_layout(template='plotly_white', height=400)
    
    return fig_heatmap, top_corr_table, pair_plot_settings, fig_pair


@callback(
    [
        Output('eda-feature-importance-chart', 'figure'),
        Output('eda-feature-importance-table', 'children')
    ],
    Input('eda-data-store', 'data'),
    Input('eda-fi-top-n', 'value'),
    Input('eda-fi-sort', 'value')
)
def update_feature_importance_tab(
    data: Optional[Dict],
    top_n: int,
    sort_by: str
) -> tuple:
    """Update feature importance tab"""
    if not data:
        return go.Figure(), html.Div()
    
    # TODO: Get actual feature importance from model
    # For now, generate random importance scores
    numeric_cols = data['numeric_columns']
    
    np.random.seed(42)
    importance_scores = np.random.rand(len(numeric_cols))
    
    fi_df = pd.DataFrame({
        'Feature': numeric_cols,
        'Importance': importance_scores
    })
    
    # Sort
    if sort_by == 'desc':
        fi_df = fi_df.sort_values('Importance', ascending=False)
    elif sort_by == 'asc':
        fi_df = fi_df.sort_values('Importance', ascending=True)
    else:  # name
        fi_df = fi_df.sort_values('Feature')
    
    # Limit to top N
    fi_df = fi_df.head(top_n)
    
    # Bar chart
    fig = go.Figure(data=go.Bar(
        x=fi_df['Importance'],
        y=fi_df['Feature'],
        orientation='h',
        marker_color='steelblue'
    ))
    
    fig.update_layout(
        title=f'Top {top_n} Feature Importances',
        xaxis_title='Importance Score',
        yaxis_title='Feature',
        template='plotly_white',
        height=max(400, top_n * 20),
        yaxis={'categoryorder': 'total ascending' if sort_by == 'asc' else 'total descending'}
    )
    
    # Table
    fi_table = dbc.Table.from_dataframe(
        fi_df.round(4),
        striped=True,
        bordered=True,
        hover=True,
        responsive=True,
        size='sm'
    )
    
    return fig, fi_table


def register_callbacks(app):
    """
    Register all EDA callbacks with the app.
    
    Args:
        app: Dash app instance
    """
    # Callbacks are registered using @callback decorator
    pass

