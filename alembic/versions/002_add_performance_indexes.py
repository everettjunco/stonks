"""Add performance indexes for common queries.

Revision ID: 002
Revises: 001
Create Date: 2025-11-30

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '002'
down_revision = '001'
branch_labels = None
depends_on = None


def upgrade():
    """Add indexes for improved query performance."""
    # Add composite index on model_runs for common query patterns
    op.create_index(
        'idx_model_runs_status_ticker',
        'model_runs',
        ['status', 'ticker'],
        unique=False
    )
    
    # Add index on predictions for date range queries
    op.create_index(
        'idx_predictions_date',
        'predictions',
        ['date'],
        unique=False
    )
    
    # Add index on metrics for metric_name lookups
    op.create_index(
        'idx_metrics_name_dataset',
        'metrics',
        ['metric_name', 'dataset_type'],
        unique=False
    )


def downgrade():
    """Remove performance indexes."""
    op.drop_index('idx_metrics_name_dataset', table_name='metrics')
    op.drop_index('idx_predictions_date', table_name='predictions')
    op.drop_index('idx_model_runs_status_ticker', table_name='model_runs')

