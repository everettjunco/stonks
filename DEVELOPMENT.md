# Development Guide

## Initial Setup

### Quick Start

Run the setup script to configure your development environment:

```bash
./setup.sh
```

This will:
- Create a Python virtual environment
- Install all dependencies
- Set up pre-commit hooks
- Create necessary directories
- Create .env file from template

### Manual Setup

If you prefer to set up manually:

```bash
# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Install pre-commit hooks
pre-commit install

# Copy environment template
cp .env.example .env

# Edit .env with your settings
nano .env
```

## Running Tests

### All Tests

```bash
pytest
```

### Unit Tests Only

```bash
pytest tests/unit -v
```

### Integration Tests

```bash
pytest tests/integration -v
```

### With Coverage

```bash
pytest --cov=. --cov-report=html
```

View coverage report at `htmlcov/index.html`

### Specific Test File

```bash
pytest tests/unit/test_config.py -v
```

### Run Tests Matching Pattern

```bash
pytest -k "test_model" -v
```

## Code Quality

### Linting

```bash
# Check with flake8
flake8 . --exclude=stonks,venv,env

# Format with black
black . --exclude '/(stonks|venv|env)/'

# Sort imports with isort
isort . --skip stonks --skip venv --skip env

# Security check with bandit
bandit -r . -x ./stonks,./venv,./env,./tests
```

### Pre-commit Hooks

Pre-commit hooks run automatically on `git commit`. To run manually:

```bash
pre-commit run --all-files
```

## Running the Application

### Development Server

```bash
source venv/bin/activate
uvicorn server:app --reload --host 0.0.0.0 --port 8000
```

Access at: http://localhost:8000

### Celery Worker (for async tasks)

In a separate terminal:

```bash
source venv/bin/activate
celery -A celery_app worker --loglevel=info
```

### Redis (required for Celery)

```bash
# Using Docker
docker run -d -p 6379:6379 redis:7

# Or install locally
# Ubuntu/Debian
sudo apt-get install redis-server
sudo systemctl start redis

# macOS
brew install redis
brew services start redis
```

### PostgreSQL (for production)

```bash
# Using Docker
docker run -d \
  -p 5432:5432 \
  -e POSTGRES_USER=stonks \
  -e POSTGRES_PASSWORD=stonks \
  -e POSTGRES_DB=stonks \
  postgres:15

# Or install locally and create database
createdb stonks
```

## Project Structure

```
stonks/
├── config/              # Configuration files
├── data/                # Data management layer
│   ├── fetchers/        # Data fetchers (Yahoo, FRED)
│   ├── preprocessing/   # Data preprocessing
│   └── db/              # Database models (Sprint 2)
├── features/            # Feature engineering
│   ├── indicators/      # Technical indicators
│   └── transformers/    # Feature transformers
├── modeling/            # ML models and pipelines
│   ├── models/          # Model implementations
│   └── pipeline/        # Model pipeline steps
├── pipeline/            # Main pipeline orchestration
├── server/              # FastAPI server
├── tests/               # Test suite
│   ├── unit/            # Unit tests
│   ├── integration/     # Integration tests
│   ├── e2e/             # End-to-end tests
│   └── performance/     # Performance tests
└── utils/               # Utility functions
```

## Development Workflow

### TDD Approach (Red-Green-Refactor)

1. **Red**: Write a failing test
```bash
pytest tests/unit/test_new_feature.py::test_new_functionality
```

2. **Green**: Implement minimal code to pass the test
```python
# Implement feature
```

3. **Refactor**: Improve code while keeping tests green
```bash
pytest tests/unit/test_new_feature.py
```

### Adding a New Model

1. Create model file in `modeling/models/`
2. Inherit from `BaseModel`
3. Implement required methods: `fit`, `predict`, `save`, `load`
4. Register with `@register_model("model_name")` decorator
5. Add model config to `config/models_config.json`
6. Write unit tests in `tests/unit/modeling/models/`

Example:
```python
from modeling.model_registry import register_model
from modeling.models.base_model import BaseModel

@register_model("new_model")
class NewModel(BaseModel):
    def fit(self, X, y):
        # Implementation
        pass
    
    def predict(self, X):
        # Implementation
        pass
    
    def save(self, path):
        # Implementation
        pass
    
    def load(self, path):
        # Implementation
        pass
```

### Adding a New Indicator

1. Create indicator file in `features/indicators/`
2. Inherit from `BaseIndicator`
3. Implement `compute(df)` method
4. Register with `@register_indicator("INDICATOR_NAME")` decorator
5. Write unit tests in `tests/unit/features/indicators/`

Example:
```python
from features.registry import register_indicator
from features.indicators.base_indicator import BaseIndicator

@register_indicator("NEW_INDICATOR")
class NewIndicator(BaseIndicator):
    def compute(self, df):
        # Calculate indicator
        df['NEW_INDICATOR'] = ...
        return df
```

### Adding a New Transformer

1. Create transformer file in `features/transformers/` or `data/preprocessing/transformers/`
2. Inherit from `BaseTransformer` or `BaseEstimator, TransformerMixin`
3. Implement `fit(X)` and `transform(X)` methods
4. Add to transformer map in respective pipeline
5. Write unit tests

## Environment Variables

Key environment variables (see `.env.example` for full list):

- `DATABASE_URL`: PostgreSQL connection string
- `REDIS_URL`: Redis connection string
- `FRED_API_KEY`: FRED API key for macro data
- `LOG_LEVEL`: Logging level (DEBUG, INFO, WARNING, ERROR)
- `APP_ENV`: Environment (development, staging, production)

## Debugging

### Enable Debug Logging

```bash
# In .env
LOG_LEVEL=DEBUG
```

### Interactive Debugging

Add breakpoint in code:
```python
import pdb; pdb.set_trace()
```

Or use pytest with pdb:
```bash
pytest --pdb
```

### Profile Performance

```bash
# Install memory profiler
pip install memory_profiler

# Profile memory
python -m memory_profiler script.py

# Profile time
python -m cProfile -o output.prof script.py
```

## Common Issues

### Import Errors

Ensure you're in the virtual environment and project root:
```bash
source venv/bin/activate
cd /home/joe/dev/stonks
```

### Test Failures

Run with verbose output to see details:
```bash
pytest -vv --tb=long
```

### Redis Connection Errors

Ensure Redis is running:
```bash
redis-cli ping
# Should return: PONG
```

### Database Connection Errors

Check DATABASE_URL in .env and ensure PostgreSQL is running:
```bash
psql $DATABASE_URL -c "SELECT 1;"
```

## Contributing

1. Create a feature branch
2. Write tests first (TDD)
3. Implement feature
4. Run tests and linting
5. Commit with descriptive message
6. Push and create pull request

## Sprint Progress

- [x] Sprint 0: Foundation & Testing Infrastructure
- [x] Sprint 1: Security Hardening & Critical Bugs
- [x] Sprint 2: Database Migration & Data Layer
- [x] Sprint 3: Data Pipeline Refactoring
- [x] Sprint 4: Feature Engineering Improvements
- [x] Sprint 5: Model Pipeline & Cross-Validation
- [x] Sprint 6: API Hardening & Backend Preparation
- [x] Sprint 7: Performance Optimization
- [ ] Sprint 8: Documentation & Polish (Skipped - Backend ready for deployment)

