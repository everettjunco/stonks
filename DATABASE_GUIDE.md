# Database Integration Quick Reference Guide

This guide provides quick examples and references for using the new database features added in Sprint 2.

## Table of Contents
1. [Setup](#setup)
2. [Using DataManagerDB](#using-datamanagerdb)
3. [Using Repositories](#using-repositories)
4. [Running Migrations](#running-migrations)
5. [Data Migration](#data-migration)
6. [Troubleshooting](#troubleshooting)

## Setup

### 1. Set Environment Variables

Create a `.env` file (copy from `.env.example`):

```bash
cp .env.example .env
```

Edit `.env` and set your database URL:

```bash
DATABASE_URL=postgresql://stonks_user:stonks_password@localhost:5432/stonks_db
```

### 2. Create Database

```bash
# Connect to PostgreSQL
psql -U postgres

# Create database and user
CREATE DATABASE stonks_db;
CREATE USER stonks_user WITH PASSWORD 'stonks_password';
GRANT ALL PRIVILEGES ON DATABASE stonks_db TO stonks_user;
\q
```

### 3. Run Migrations

```bash
# Initialize database schema
alembic upgrade head
```

## Using DataManagerDB

### Basic Usage

```python
from data.data_manager_db import DataManagerDB
from data.db.session import init_db

# Initialize database connection
init_db()

# Create data manager with DB support
data_manager = DataManagerDB(config, use_db=True)

# Load data (tries DB → cache → API)
df = data_manager.load_raw_data(
    ticker='AAPL',
    start_date='2020-01-01',
    end_date='2023-12-31'
)
```

### Force Refresh from API

```python
# Bypass cache and DB, fetch fresh data
df = data_manager.load_raw_data(
    ticker='AAPL',
    start_date='2020-01-01',
    end_date='2023-12-31',
    force_refresh=True
)
```

### Fallback to File Cache Only

```python
# Disable database, use only file cache
data_manager = DataManagerDB(config, use_db=False)
df = data_manager.load_raw_data(ticker='AAPL')
```

## Using Repositories

### StockRepository

```python
from data.db.session import get_db_session
from data.repositories import StockRepository
from datetime import date
import pandas as pd

with get_db_session() as session:
    repo = StockRepository(session)
    
    # Insert new stock data
    df = pd.DataFrame({
        'Date': [date(2023, 1, 1), date(2023, 1, 2)],
        'Open': [148.0, 149.0],
        'High': [152.0, 153.0],
        'Low': [147.0, 148.0],
        'Close': [150.0, 151.0],
        'Volume': [1000000, 1100000],
    })
    repo.insert_stock_data('AAPL', df)
    session.commit()
    
    # Query stock data
    df = repo.get_stock_data(
        'AAPL',
        start_date=date(2023, 1, 1),
        end_date=date(2023, 1, 31)
    )
    
    # Get latest date
    latest = repo.get_latest_date('AAPL')
    print(f"Latest data: {latest}")
    
    # Update existing data (upsert)
    repo.upsert_stock_data('AAPL', df)
    session.commit()
```

### MacroRepository

```python
from data.repositories import MacroRepository

with get_db_session() as session:
    repo = MacroRepository(session)
    
    # Insert macro indicator data
    df = pd.DataFrame({
        'DATE': [date(2023, 1, 1), date(2023, 2, 1)],
        'GDP': [25000.0, 25100.0],
    })
    repo.insert_macro_data(
        series_id='GDP',
        df=df,
        value_column='GDP',
        series_name='Gross Domestic Product'
    )
    session.commit()
    
    # Query macro data
    df = repo.get_macro_data('GDP', start_date=date(2023, 1, 1))
```

### ModelRepository

```python
from data.repositories import ModelRepository
import pandas as pd

with get_db_session() as session:
    repo = ModelRepository(session)
    
    # Create model run
    model_run_id = repo.create_model_run(
        ticker='AAPL',
        model_type='LSTM',
        start_date=date(2022, 1, 1),
        end_date=date(2023, 1, 1),
        config_hash='abc123',
        hyperparameters={'units': 50, 'epochs': 100},
        feature_names=['close', 'volume', 'sma_20'],
        status='training'
    )
    session.commit()
    
    # Update status
    repo.update_model_run_status(
        model_run_id,
        status='completed',
        model_path='/models/lstm_001.h5'
    )
    session.commit()
    
    # Save predictions
    predictions_df = pd.DataFrame({
        'date': [date(2023, 1, 2), date(2023, 1, 3)],
        'predicted_value': [151.0, 152.0],
        'actual_value': [150.5, 151.8],
    })
    repo.save_predictions(model_run_id, predictions_df)
    session.commit()
    
    # Save metrics
    metrics = {
        'rmse': 2.5,
        'mae': 1.8,
        'r2': 0.95
    }
    repo.save_metrics(model_run_id, metrics, dataset_type='test')
    session.commit()
    
    # Query model runs
    runs = repo.get_model_runs_by_ticker('AAPL')
    for run in runs:
        print(f"Run {run.id}: {run.model_type} - {run.status}")
    
    # Get predictions
    predictions = repo.get_predictions(model_run_id)
    
    # Get metrics
    metrics = repo.get_metrics(model_run_id, dataset_type='test')
    print(f"RMSE: {metrics['rmse']}")
```

## Running Migrations

### Check Current Version

```bash
alembic current
```

### Upgrade to Latest

```bash
alembic upgrade head
```

### Downgrade One Version

```bash
alembic downgrade -1
```

### Create New Migration

```bash
# After modifying models, auto-generate migration
alembic revision --autogenerate -m "Description of changes"
```

### View Migration History

```bash
alembic history --verbose
```

## Data Migration

### Migrate Cache Files to Database

```bash
# Dry run (no changes, just preview)
python scripts/migrate_cache_to_db.py --dry-run

# Actual migration (default cache directory)
python scripts/migrate_cache_to_db.py

# Custom cache directory
python scripts/migrate_cache_to_db.py --cache-dir /path/to/cache
```

### Migration Script Output

```
2025-11-30 12:00:00 - INFO - Found 10 feather files to migrate
2025-11-30 12:00:01 - INFO - Processing: raw_data_AAPL_2020-01-01_2023-12-31.feather
2025-11-30 12:00:02 - INFO - Loaded 1000 rows from raw_data_AAPL_2020-01-01_2023-12-31.feather
2025-11-30 12:00:02 - INFO - Detected data type: stock
2025-11-30 12:00:03 - INFO - Migrated 1000 stock records for AAPL
...
============================================================
MIGRATION SUMMARY
============================================================
Files found:     10
Files migrated:  10
Files failed:    0
Records migrated: 10000
============================================================
```

## Troubleshooting

### Database Connection Failed

**Error:** `could not connect to server: Connection refused`

**Solution:**
1. Check if PostgreSQL is running: `sudo systemctl status postgresql`
2. Start PostgreSQL: `sudo systemctl start postgresql`
3. Verify DATABASE_URL in `.env`

### Permission Denied

**Error:** `permission denied for table stock_prices`

**Solution:**
```sql
-- Connect as postgres user
psql -U postgres -d stonks_db

-- Grant permissions
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO stonks_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO stonks_user;
```

### Migration Fails

**Error:** `Target database is not up to date`

**Solution:**
```bash
# Check current version
alembic current

# Upgrade to latest
alembic upgrade head
```

### Duplicate Key Error

**Error:** `duplicate key value violates unique constraint`

**Solution:**
Use `upsert` methods instead of `insert`:
```python
# Instead of insert_stock_data
repo.upsert_stock_data('AAPL', df)
```

### Out of Memory During Migration

**Solution:**
Process files in smaller batches:
```python
# Modify migrate_cache_to_db.py
# Add batch processing logic or migrate files individually
```

## Advanced Usage

### Custom Database Session

```python
from data.db.session import create_db_engine
from sqlalchemy.orm import sessionmaker

# Create custom engine with specific pool size
engine = create_db_engine(
    database_url='postgresql://user:pass@host/db',
    pool_size=10,
    max_overflow=20
)

# Create session
Session = sessionmaker(bind=engine)
session = Session()

# Use with repositories
repo = StockRepository(session)
```

### Transaction Management

```python
with get_db_session() as session:
    try:
        repo = StockRepository(session)
        repo.insert_stock_data('AAPL', df1)
        repo.insert_stock_data('MSFT', df2)
        # Commit happens automatically on context exit
    except Exception as e:
        # Rollback happens automatically on exception
        logger.error(f"Transaction failed: {e}")
        raise
```

### Bulk Operations

```python
# Use bulk operations for better performance
with get_db_session() as session:
    repo = StockRepository(session)
    
    # Process multiple tickers
    tickers = ['AAPL', 'MSFT', 'GOOGL', 'AMZN']
    for ticker in tickers:
        df = fetch_data(ticker)
        repo.upsert_stock_data(ticker, df)
    
    # Single commit for all operations
    session.commit()
```

## Best Practices

1. **Always Use Repositories** - Never query ORM models directly from business logic
2. **Use Context Managers** - Always use `with get_db_session()` for automatic cleanup
3. **Handle Exceptions** - Database operations can fail, always use try/except
4. **Upsert for Updates** - Use upsert methods to handle duplicate data gracefully
5. **Keep File Cache** - Maintain file-based cache as backup
6. **Test with SQLite** - Use in-memory SQLite for fast unit tests
7. **Monitor Performance** - Add indexes if queries are slow
8. **Regular Backups** - Schedule database backups
9. **Use Migrations** - Never modify database schema manually
10. **Log Everything** - Database operations should be well-logged

## Performance Tips

1. **Batch Operations** - Insert/update multiple records in one transaction
2. **Use Indexes** - Ensure frequently queried columns are indexed
3. **Connection Pooling** - Configure appropriate pool size
4. **Query Optimization** - Use date range filters to limit results
5. **Async Operations** - Consider async DB operations for high-throughput scenarios

## Testing

### Running Database Tests

```bash
# All database tests
pytest tests/unit/data/test_db_schema.py tests/unit/data/repositories/ -v

# Specific test
pytest tests/unit/data/repositories/test_stock_repository.py::TestStockRepository::test_insert_stock_data -v
```

### Test with Real Database

```bash
# Set testing database URL
export DATABASE_URL=postgresql://test_user:test_pass@localhost/test_db
export TESTING=true

# Run tests
pytest tests/integration/
```

---

For more information, see:
- `SPRINT_2_COMPLETE.md` - Detailed Sprint 2 summary
- `stonks.plan.md` - Overall project plan
- `data/db/models.py` - Database schema definitions
- `data/repositories/` - Repository implementations

