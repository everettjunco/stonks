# Stonks Frontend

Dash-based frontend for the Stonks ML Stock Prediction platform.

## Overview

This is a standalone Dash application that communicates with the FastAPI backend via REST API and WebSocket for real-time updates.

## Setup

### Prerequisites

- Python 3.9+
- Backend API running (see main project README)

### Installation

```bash
# From the frontend directory
pip install -r requirements.txt
```

### Configuration

1. Copy `.env.example` to `.env`:

```bash
cp .env.example .env
```

2. Edit `.env` and configure:

```env
BACKEND_API_URL=http://localhost:8000
API_KEY=your-api-key-here
WS_URL=ws://localhost:8000
DASH_HOST=0.0.0.0
DASH_PORT=8050
DASH_DEBUG=True
ENVIRONMENT=development
```

## Running the Application

### Development

```bash
python app.py
```

The application will be available at `http://localhost:8050`

### Production

For production deployment, use a production WSGI server:

```bash
gunicorn app:server -b 0.0.0.0:8050 --workers 4
```

## Testing

Run all tests:

```bash
pytest
```

Run with coverage:

```bash
pytest --cov=frontend --cov-report=html
```

Run specific test types:

```bash
# Unit tests only
pytest -m unit

# Integration tests only  
pytest -m integration

# Exclude slow tests
pytest -m "not slow"
```

## Project Structure

```
frontend/
├── api/                    # Backend API client
│   ├── client.py          # HTTP client with retry logic
│   └── services/          # Service wrappers
│       ├── data_service.py
│       ├── model_service.py
│       ├── job_service.py
│       └── prediction_service.py
├── components/            # Reusable UI components
│   └── navbar.py
├── pages/                 # Page layouts (to be added)
├── callbacks/             # Dash callbacks (to be added)
├── store/                 # State management (to be added)
├── utils/                 # Utility functions (to be added)
├── websocket/             # WebSocket client (to be added)
├── app.py                 # Main application
├── config.py              # Configuration management
└── requirements.txt       # Python dependencies
```

## Development

### Adding a New Page

1. Create page layout in `frontend/pages/your_page.py`
2. Create callbacks in `frontend/callbacks/your_page_callbacks.py`
3. Register page in app routing
4. Add navigation link to navbar

### Adding a New Component

1. Create component in `frontend/components/your_component.py`
2. Write tests in `tests/frontend/components/test_your_component.py`
3. Export from `frontend/components/__init__.py`

### Code Style

This project follows PEP 8 style guidelines:

```bash
# Format code
black frontend/

# Lint code
flake8 frontend/
```

## Architecture

### Communication Flow

```
Frontend (Dash) → HTTP REST API → Backend (FastAPI)
                ↓
             WebSocket → Real-time job updates
```

### State Management

The application uses Dash's `dcc.Store` components for state management:

- `data-store`: Loaded raw data
- `config-store`: User configuration
- `pipeline-state`: Current pipeline stage
- `session-store`: Session data

### Authentication

Currently using shared API key authentication. Multi-user authentication with JWT will be implemented in future sprints.

## Sprint 8 Status

✅ **Completed:**
- Project structure and dependencies
- Configuration management
- API client layer with retry logic
- Backend service wrappers (Data, Model, Job, Prediction)
- Basic Dash app structure
- Testing infrastructure

🚧 **Next Steps (Sprint 9):**
- WebSocket integration for real-time updates
- Job tracking UI
- Job progress component

## License

See main project LICENSE

