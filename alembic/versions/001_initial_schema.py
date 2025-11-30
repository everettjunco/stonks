"""Initial schema with stock, macro, commodity, model_run, prediction, metric tables

Revision ID: 001
Revises: 
Create Date: 2025-11-30 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '001'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create all initial tables."""
    # Create stock_prices table
    op.create_table(
        'stock_prices',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('ticker', sa.String(length=10), nullable=False),
        sa.Column('date', sa.Date(), nullable=False),
        sa.Column('open', sa.Float(), nullable=True),
        sa.Column('high', sa.Float(), nullable=True),
        sa.Column('low', sa.Float(), nullable=True),
        sa.Column('close', sa.Float(), nullable=False),
        sa.Column('volume', sa.Float(), nullable=True),
        sa.Column('adjusted_close', sa.Float(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('ticker', 'date', name='uq_stock_ticker_date')
    )
    op.create_index('idx_stock_ticker_date', 'stock_prices', ['ticker', 'date'])
    op.create_index(op.f('ix_stock_prices_ticker'), 'stock_prices', ['ticker'])
    op.create_index(op.f('ix_stock_prices_date'), 'stock_prices', ['date'])
    
    # Create macro_indicators table
    op.create_table(
        'macro_indicators',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('series_id', sa.String(length=50), nullable=False),
        sa.Column('date', sa.Date(), nullable=False),
        sa.Column('value', sa.Float(), nullable=False),
        sa.Column('series_name', sa.String(length=200), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('series_id', 'date', name='uq_macro_series_date')
    )
    op.create_index('idx_macro_series_date', 'macro_indicators', ['series_id', 'date'])
    op.create_index(op.f('ix_macro_indicators_series_id'), 'macro_indicators', ['series_id'])
    op.create_index(op.f('ix_macro_indicators_date'), 'macro_indicators', ['date'])
    
    # Create commodities table
    op.create_table(
        'commodities',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('commodity_name', sa.String(length=50), nullable=False),
        sa.Column('date', sa.Date(), nullable=False),
        sa.Column('price', sa.Float(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('commodity_name', 'date', name='uq_commodity_name_date')
    )
    op.create_index('idx_commodity_name_date', 'commodities', ['commodity_name', 'date'])
    op.create_index(op.f('ix_commodities_commodity_name'), 'commodities', ['commodity_name'])
    op.create_index(op.f('ix_commodities_date'), 'commodities', ['date'])
    
    # Create model_runs table
    op.create_table(
        'model_runs',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('ticker', sa.String(length=10), nullable=False),
        sa.Column('model_type', sa.String(length=50), nullable=False),
        sa.Column('start_date', sa.Date(), nullable=False),
        sa.Column('end_date', sa.Date(), nullable=False),
        sa.Column('config_hash', sa.String(length=64), nullable=False),
        sa.Column('hyperparameters', sa.JSON(), nullable=True),
        sa.Column('feature_names', sa.JSON(), nullable=True),
        sa.Column('model_path', sa.String(length=500), nullable=True),
        sa.Column('status', sa.String(length=20), nullable=False, server_default='pending'),
        sa.Column('error_message', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('completed_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_model_ticker_created', 'model_runs', ['ticker', 'created_at'])
    op.create_index(op.f('ix_model_runs_ticker'), 'model_runs', ['ticker'])
    op.create_index(op.f('ix_model_runs_created_at'), 'model_runs', ['created_at'])
    
    # Create predictions table
    op.create_table(
        'predictions',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('model_run_id', sa.Integer(), nullable=False),
        sa.Column('date', sa.Date(), nullable=False),
        sa.Column('predicted_value', sa.Float(), nullable=False),
        sa.Column('actual_value', sa.Float(), nullable=True),
        sa.Column('lower_bound', sa.Float(), nullable=True),
        sa.Column('upper_bound', sa.Float(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['model_run_id'], ['model_runs.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('model_run_id', 'date', name='uq_prediction_run_date')
    )
    op.create_index('idx_prediction_run_date', 'predictions', ['model_run_id', 'date'])
    op.create_index(op.f('ix_predictions_model_run_id'), 'predictions', ['model_run_id'])
    op.create_index(op.f('ix_predictions_date'), 'predictions', ['date'])
    
    # Create metrics table
    op.create_table(
        'metrics',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('model_run_id', sa.Integer(), nullable=False),
        sa.Column('metric_name', sa.String(length=50), nullable=False),
        sa.Column('metric_value', sa.Float(), nullable=False),
        sa.Column('dataset_type', sa.String(length=20), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['model_run_id'], ['model_runs.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('model_run_id', 'metric_name', 'dataset_type', 
                          name='uq_metric_run_name_dataset')
    )
    op.create_index('idx_metric_run_name', 'metrics', ['model_run_id', 'metric_name'])
    op.create_index(op.f('ix_metrics_model_run_id'), 'metrics', ['model_run_id'])


def downgrade() -> None:
    """Drop all tables in reverse order."""
    op.drop_table('metrics')
    op.drop_table('predictions')
    op.drop_table('model_runs')
    op.drop_table('commodities')
    op.drop_table('macro_indicators')
    op.drop_table('stock_prices')

