<!-- 976bde86-a9fd-4350-a143-e7f7346e2daa 364664e0-4c7e-43a6-93fa-8f4852d4634c -->
# Dash Frontend Build Plan

## Architecture Overview

**Frontend**: Standalone Dash application (separate process)
**Backend**: Existing FastAPI server with REST API + WebSocket endpoints
**Communication**: HTTP REST API calls + WebSocket for real-time updates
**Authentication**: Shared API key (with stubbed multi-user support)
**Deployment**: Separate services that can scale independently

---

## Sprint 8: Frontend Foundation & Setup (1 week)

### Goals

Set up Dash application structure, testing infrastructure, and basic API integration.

### Tasks

**1. Project Structure & Dependencies**

*Implementation:*

- Create `frontend/` directory at project root
- Create `frontend/app.py` as main Dash application entry point
- Create `frontend/requirements.txt` with dependencies:
- `dash>=2.14.0`
- `dash-bootstrap-components>=1.5.0`
- `plotly>=5.18.0`
- `requests>=2.31.0`
- `python-socketio>=5.10.0`
- `python-dotenv>=1.0.0`
- `pytest>=7.4.0`
- `pytest-dash>=4.0.0`
- Create `frontend/.env.example` with:
- `BACKEND_API_URL=http://localhost:8000`
- `API_KEY=your-api-key-here`
- `WS_URL=ws://localhost:8000`
- `DASH_HOST=0.0.0.0`
- `DASH_PORT=8050`
- `DASH_DEBUG=True`

**2. Configuration Management**

*Test First (Red):*

- `tests/frontend/test_config.py`:
- Test config loads from environment variables
- Test defaults are used when env vars missing
- Test API key is required
- Test validates URLs are properly formatted

*Implementation (Green):*

- Create `frontend/config.py`:
- `FrontendConfig` class to load environment variables
- Validate required settings (API_KEY, BACKEND_API_URL)
- Provide sensible defaults
- Support multiple environments (dev, staging, prod)

**3. API Client Layer**

*Test First (Red):*

- `tests/frontend/api/test_api_client.py`:
- Test client adds API key to headers
- Test handles connection errors gracefully
- Test retries on timeout
- Test parses JSON responses correctly
- Test handles 401/403 authentication errors
- Test handles 429 rate limiting

*Implementation (Green):*

- Create `frontend/api/client.py`:
- `APIClient` class with base request handling
- Automatic API key injection in headers
- Request timeout configuration
- Retry logic with exponential backoff
- Error response parsing
- Rate limit handling with backoff
- Methods:
- `_request(method, endpoint, **kwargs)` - base request method
- `get(endpoint, params=None)` 
- `post(endpoint, json=None)`
- `delete(endpoint)`

**4. Backend Service Wrappers**

*Test First (Red):*

- `tests/frontend/api/test_services.py`:
- Test DataService.get_tickers() returns list
- Test DataService.get_data() returns formatted data
- Test ModelService.train_model() returns job_id
- Test JobService.get_status() returns job status
- Test handles API errors appropriately

*Implementation (Green):*

- Create `frontend/api/services/`:
- `data_service.py`:
- `DataService` class wrapping `/api/v1/data/*` endpoints
- `get_tickers(query=None)` - fetch available tickers
- `get_data(ticker, start_date, end_date, limit, offset)` - fetch OHLCV data
- `export_data(ticker, start_date, end_date, format)` - export CSV/JSON
- `model_service.py`:
- `ModelService` class wrapping `/api/v1/models/*` endpoints
- `train_model(request_data)` - start training job
- `list_models(filters)` - list trained models
- `get_model(model_id)` - get model details
- `delete_model(model_id)` - soft delete model
- `job_service.py`:
- `JobService` class wrapping `/api/v1/jobs/*` endpoints
- `get_status(job_id)` - get job status
- `get_results(job_id)` - get job results
- `cancel_job(job_id)` - cancel running job
- `prediction_service.py`:
- `PredictionService` class wrapping `/api/v1/predictions/*` endpoints
- `generate_prediction(request_data)` - single prediction
- `batch_predict(requests)` - batch predictions

**5. Basic Dash App Structure**

*Test First (Red):*

- `tests/frontend/test_app_structure.py`:
- Test app initializes without errors
- Test app has correct title
- Test app uses Bootstrap theme
- Test app serves on configured port

*Implementation (Green):*

- Create `frontend/app.py`:
- Initialize Dash app with `dash_bootstrap_components` theme
- Set app title: "Stonks - ML Stock Prediction"
- Configure external stylesheets
- Basic layout structure with navbar
- Run configuration (host, port, debug from config)
- Create `frontend/components/navbar.py`:
- `create_navbar()` function returning dbc.NavbarSimple
- Logo/brand text
- Navigation links (will expand in later sprints)

**6. Testing Infrastructure**

*Implementation:*

- Create `tests/frontend/conftest.py`:
- `@pytest.fixture` for mock API client
- `@pytest.fixture` for sample API responses
- `@pytest.fixture` for test config
- Mock backend server fixture using `responses` library
- Create `pytest.ini` for frontend tests:
- Configure test discovery for `tests/frontend/`
- Coverage settings
- Markers for integration vs unit tests

---

## Sprint 9: WebSocket Integration & Job Tracking (1 week)

### Goals

Implement WebSocket connection for real-time job progress updates and create job tracking UI.

### Tasks

**1. Backend WebSocket Endpoint**

*Test First (Red):*

- `tests/integration/api/test_websocket_jobs.py`:
- Test WebSocket connection established
- Test client receives job status updates
- Test multiple clients can subscribe to different jobs
- Test connection cleanup on disconnect
- Test authentication via query param

*Implementation (Green):*

- Install `python-socketio` and `aioredis` on backend
- Create `server/websocket.py`:
- SocketIO server initialization
- `/ws/jobs/{job_id}` namespace
- Authentication via API key in connection params
- Subscribe to Redis pub/sub for job updates
- Broadcast job progress to subscribed clients
- Handle connect/disconnect events
- Update `celery_app.py`:
- Publish job status updates to Redis pub/sub
- Emit updates after each pipeline stage
- Include progress, stage, and message in updates
- Update `server.py`:
- Mount SocketIO app
- Configure CORS for WebSocket connections

**2. Frontend WebSocket Client**

*Test First (Red):*

- `tests/frontend/websocket/test_ws_client.py`:
- Test establishes connection to backend
- Test subscribes to job updates
- Test receives and parses updates
- Test reconnects on disconnect
- Test handles authentication

*Implementation (Green):*

- Create `frontend/websocket/client.py`:
- `WebSocketClient` class using `python-socketio`
- `connect()` - establish connection with API key
- `subscribe_job(job_id, callback)` - subscribe to job updates
- `unsubscribe_job(job_id)` - unsubscribe from job
- Auto-reconnect logic
- Connection state management
- Create `frontend/websocket/job_listener.py`:
- `JobListener` class to manage job subscriptions
- Callback registry for job updates
- Thread-safe update handling

**3. Job Status Store**

*Implementation:*

- Create `frontend/store/job_store.py`:
- In-memory store for active job statuses
- `update_job(job_id, status_data)` - update job status
- `get_job(job_id)` - retrieve job status
- `clear_job(job_id)` - remove completed job
- Thread-safe operations with locks

**4. Job Progress Component**

*Test First (Red):*

- `tests/frontend/components/test_job_progress.py`:
- Test renders job progress bar
- Test shows current stage
- Test updates when new status received
- Test shows completion message
- Test shows error message on failure

*Implementation (Green):*

- Create `frontend/components/job_progress.py`:
- `create_job_progress(job_id)` component factory
- Uses `dcc.Interval` for polling fallback
- Progress bar (dbc.Progress)
- Stage indicator
- Status message
- Cancel button
- Completion/error alerts
- Create `frontend/callbacks/job_callbacks.py`:
- Callback to update progress from WebSocket
- Callback to handle cancel button
- Callback for polling fallback (if WS disconnected)

**5. Job History Panel**

*Implementation:*

- Create `frontend/components/job_history.py`:
- `create_job_history_table()` component
- Table showing recent jobs (last 10)
- Columns: Job ID, Status, Ticker, Model Type, Created, Actions
- Click to view results
- Filter by status
- Create `frontend/callbacks/job_history_callbacks.py`:
- Callback to fetch job list from backend
- Callback to refresh on interval
- Callback to view job details

---

## Sprint 10: Data Selection Page (1 week)

### Goals

Build the first user-facing page for ticker and date selection.

### Tasks

**1. Config Data Fetching**

*Test First (Red):*

- `tests/frontend/api/test_config_service.py`:
- Test fetches available tickers from backend
- Test fetches available models list
- Test fetches indicator configurations
- Test caches config data

*Implementation (Green):*

- Add to `frontend/api/services/config_service.py`:
- `ConfigService` class
- `get_available_tickers()` - calls `/api/v1/data/tickers`
- `get_available_models()` - reads from backend config
- `get_indicators_config()` - fetches indicator parameters
- In-memory caching with TTL

**2. Data Selection Layout**

*Implementation:*

- Create `frontend/pages/data_selection.py`:
- Page layout using `dbc.Container`
- Ticker dropdown (searchable, multi-select for future)
- Date range picker (start_date, end_date)
- Available indicators checklist
- "Load Data" button
- Data preview section (initially hidden)
- Register page in `frontend/app.py` routing

**3. Data Preview Component**

*Test First (Red):*

- `tests/frontend/components/test_data_preview.py`:
- Test displays data summary statistics
- Test shows first/last rows
- Test renders time series plot
- Test handles empty data

*Implementation (Green):*

- Create `frontend/components/data_preview.py`:
- `create_data_preview(data)` component factory
- Summary statistics table (rows, date range, columns)
- Head/tail data table (first 5, last 5 rows)
- Plotly line chart for Close price over time
- Responsive layout with tabs

**4. Data Selection Callbacks**

*Test First (Red):*

- `tests/frontend/callbacks/test_data_callbacks.py`:
- Test load data on button click
- Test validates date range (end > start)
- Test shows loading spinner during fetch
- Test displays preview after load
- Test shows error message on failure

*Implementation (Green):*

- Create `frontend/callbacks/data_callbacks.py`:
- Callback for "Load Data" button:
- Validate inputs (ticker selected, valid dates)
- Call `DataService.get_data()`
- Update `dcc.Store` with loaded data
- Show preview component
- Handle errors with toast notifications
- Callback to populate ticker dropdown:
- Fetch from `ConfigService.get_available_tickers()`
- Update dropdown options on page load

**5. State Management**

*Implementation:*

- Create `frontend/store/data_store.py`:
- `dcc.Store(id='data-store')` - loaded raw data
- `dcc.Store(id='config-store')` - user configuration
- `dcc.Store(id='pipeline-state')` - current pipeline stage
- Helper functions to serialize/deserialize for dcc.Store

---

## Sprint 11: Preprocessing & Feature Engineering Pages (1 week)

### Goals

Build UI for preprocessing configuration and feature engineering setup.

### Tasks

**1. Preprocessing Configuration Layout**

*Implementation:*

- Create `frontend/pages/preprocessing.py`:
- Page layout with sections for each preprocessing step
- **Imputation Section**:
- Strategy dropdown (ffill, bfill, mean, median, interpolate)
- Column-specific settings (future enhancement)
- **Scaling Section**:
- Checkbox to enable scaling
- Scaler type dropdown (MinMax, Standard, Robust)
- Columns to exclude (multi-select)
- **Stationarity Section**:
- Checkbox to apply differencing
- Difference order input (default 1)
- ADF test threshold
- **Downcasting Section**:
- Checkbox to enable downcasting
- "Preview Preprocessing" button
- "Confirm & Proceed" button

**2. Preprocessing Preview Component**

*Test First (Red):*

- `tests/frontend/components/test_preprocessing_preview.py`:
- Test displays before/after comparison
- Test shows data shape changes
- Test renders distribution plots
- Test shows stationarity test results

*Implementation (Green):*

- Create `frontend/components/preprocessing_preview.py`:
- `create_preprocessing_preview(raw_data, preview_data)` component
- Side-by-side tables (before/after)
- Shape comparison (rows, columns, dtypes)
- Distribution plots (histograms) for numeric columns
- Stationarity test results (ADF p-value)
- Memory usage comparison

**3. Preprocessing Backend Integration**

*Note:* Preprocessing happens in the full pipeline, so this is a preview-only feature using client-side transformations

*Implementation:*

- Create `frontend/utils/preprocessing_preview.py`:
- Client-side preview functions (lightweight)
- `preview_imputation(df, strategy)` - simple preview
- `preview_scaling(df, scaler_type)` - sample scaling
- Note: Full preprocessing runs in backend pipeline
- Store user selections in `config-store` for later pipeline execution

**4. Feature Engineering Layout**

*Implementation:*

- Create `frontend/pages/feature_engineering.py`:
- **Technical Indicators Section**:
- Checklist of available indicators (RSI, MACD, SMA, EMA, Bollinger Bands, Stochastic)
- Parameter inputs for each (conditionally shown)
- e.g., RSI window, MACD params, SMA/EMA periods
- **Lag Features Section**:
- Max lag input (default 360)
- Lag step input
- **Rolling Features Section**:
- Checkbox to enable
- Window sizes (multi-input)
- Functions (mean, std, min, max)
- **Feature Selection Section**:
- Correlation threshold slider (0.0 - 1.0)
- Mutual Information threshold slider
- VIF threshold slider (1.0 - 10.0)
- **Polynomial Features Section**:
- Checkbox to enable
- Degree input (2 or 3)
- "Calculate Feature Space Size" button
- Feature count estimate display
- "Confirm & Proceed" button

**5. Dynamic Indicator Parameter Forms**

*Implementation:*

- Create `frontend/components/indicator_params.py`:
- `create_indicator_params(indicator_name, config)` factory
- Dynamic form generation based on indicator config
- Parameter validation (min/max values)
- Tooltips with parameter descriptions
- Create `frontend/callbacks/indicator_callbacks.py`:
- Callback to show/hide parameter forms based on checkbox
- Callback to validate parameter inputs
- Callback to calculate estimated feature count

**6. Feature Space Calculator**

*Implementation:*

- Create `frontend/utils/feature_calculator.py`:
- `calculate_feature_space(config)` function
- Estimate total features based on:
- Base columns in data
- Selected indicators * their output count
- Lag features (max_lag / step)
- Rolling features (windows * functions)
- Polynomial features (combinatorial formula)
- Warning if feature count exceeds threshold (e.g., 1000)

---

## Sprint 12: Model Selection & Pipeline Execution (1 week)

### Goals

Build model configuration UI and implement full pipeline execution with real-time tracking.

### Tasks

**1. Model Selection Layout**

*Implementation:*

- Create `frontend/pages/model_selection.py`:
- Model type dropdown (LSTM, Random Forest, ARIMA)
- Dynamic hyperparameter form based on selected model
- **LSTM Parameters**:
- Units slider (16-256)
- Epochs slider (10-200)
- Batch size dropdown
- Dropout rate slider
- Learning rate input
- **Random Forest Parameters**:
- N estimators slider (10-500)
- Max depth slider
- Min samples split
- Min samples leaf
- **ARIMA Parameters**:
- Order (p, d, q) inputs
- Seasonal order inputs
- Train/val/test split ratio sliders
- "Start Training" button (prominent)
- Configuration summary panel

**2. Dynamic Hyperparameter Forms**

*Test First (Red):*

- `tests/frontend/components/test_model_params.py`:
- Test correct form shown for each model type
- Test parameter validation
- Test default values loaded
- Test form switches when model type changes

*Implementation (Green):*

- Create `frontend/components/model_params.py`:
- `create_model_params_form(model_type, defaults)` factory
- Forms for each model type
- Parameter validation
- Reset to defaults button
- Info tooltips for each parameter

**3. Pipeline Configuration Builder**

*Implementation:*

- Create `frontend/utils/config_builder.py`:
- `build_pipeline_config(data_config, preprocessing_config, feature_config, model_config)` function
- Merges all user selections into backend-compatible format
- Validates configuration completeness
- Returns config dict matching backend schema

**4. Pipeline Execution**

*Test First (Red):*

- `tests/frontend/callbacks/test_pipeline_callbacks.py`:
- Test builds config from all stores
- Test calls ModelService.train_model()
- Test receives job_id
- Test subscribes to WebSocket for progress
- Test navigates to results page on completion
- Test handles errors appropriately

*Implementation (Green):*

- Create `frontend/callbacks/pipeline_callbacks.py`:
- Callback for "Start Training" button:
- Gather config from all `dcc.Store` components
- Build complete pipeline config with `config_builder`
- Validate all required fields present
- Call `ModelService.train_model(config)`
- Receive job_id from backend
- Subscribe to WebSocket updates for job_id
- Navigate to pipeline execution page
- Show toast notification with job_id

**5. Pipeline Execution Page**

*Implementation:*

- Create `frontend/pages/pipeline_execution.py`:
- Large progress indicator (0-100%)
- Current stage display with icons:
- Data Loading (0-20%)
- Preprocessing (20-40%)
- Feature Engineering (40-60%)
- Model Training (60-85%)
- Evaluation (85-100%)
- Real-time log viewer (scrolling text area)
- Time elapsed counter
- ETA estimate (if available)
- Cancel pipeline button
- On completion: "View Results" button
- Create `frontend/callbacks/pipeline_execution_callbacks.py`:
- Callback to update progress from WebSocket
- Callback to append log messages
- Callback to update time elapsed
- Callback to handle cancel request
- Callback to redirect to results on completion

---

## Sprint 13: Results Visualization & EDA (1 week)

### Goals

Build comprehensive results visualization and exploratory data analysis tools.

### Tasks

**1. Results Overview Page**

*Implementation:*

- Create `frontend/pages/results.py`:
- **Model Info Card**:
- Model ID, type, ticker, date range
- Training duration
- Configuration summary (collapsible)
- **Metrics Cards**:
- Grid of metric cards (MAE, RMSE, MAPE, R²)
- Color-coded by performance (green/yellow/red thresholds)
- Trend indicators (vs. previous runs if available)
- **Predictions Chart**:
- Interactive Plotly chart
- Actual vs. Predicted lines
- Date range selector
- Zoom/pan enabled
- Export chart button
- **Residuals Chart**:
- Residuals over time
- Distribution histogram
- **Actions**:
- Download predictions CSV
- Download full report
- Run new prediction with this model
- Retrain with different params

**2. Prediction vs Actual Chart Component**

*Test First (Red):*

- `tests/frontend/components/test_prediction_chart.py`:
- Test renders chart with data
- Test handles date range filtering
- Test shows both actual and predicted
- Test calculates correlation
- Test responsive layout

*Implementation (Green):*

- Create `frontend/components/prediction_chart.py`:
- `create_prediction_chart(predictions_data)` factory
- Plotly line chart with dual traces
- Date range slider
- Hover tooltips with values
- Calculate and display correlation coefficient
- Add error bars if available
- Responsive sizing

**3. Metrics Dashboard Component**

*Implementation:*

- Create `frontend/components/metrics_dashboard.py`:
- `create_metrics_cards(metrics)` factory
- Grid layout of metric cards (dbc.CardGroup)
- Each card:
- Metric name
- Large value display
- Comparison to baseline (if available)
- Trend arrow
- Color coding (good/medium/poor)
- Configurable thresholds for colors

**4. EDA Page**

*Implementation:*

- Create `frontend/pages/eda.py`:
- **Data Overview Tab**:
- Summary statistics table
- Missing values heatmap
- Data type distribution
- **Time Series Tab**:
- Multi-line chart for all numeric columns
- Column selector
- Date range filter
- Aggregation options (daily, weekly, monthly)
- **Distributions Tab**:
- Histograms for selected columns
- Box plots
- Violin plots
- Q-Q plots for normality check
- **Correlations Tab**:
- Correlation heatmap
- Pair plot for selected variables
- Top correlations table
- **Feature Importance Tab** (if model supports):
- Bar chart of feature importances
- Top 20 features
- Sortable table

**5. Interactive Filters Component**

*Implementation:*

- Create `frontend/components/filters.py`:
- `create_date_range_filter()` component
- `create_column_selector()` component
- `create_aggregation_selector()` component
- Create `frontend/callbacks/eda_callbacks.py`:
- Callbacks to update charts based on filters
- Callback to compute statistics on filtered data
- Callback to update correlation matrix

**6. Export Functionality**

*Implementation:*

- Create `frontend/utils/export.py`:
- `export_predictions_csv(job_id)` - download from backend
- `export_chart_image(figure, filename)` - export Plotly as PNG
- `export_report_pdf(job_id)` - generate PDF report (future)

---

## Sprint 14: User Authentication Stubs & Multi-User Support (1 week)

### Goals

Implement shared API key authentication and stub out multi-user authentication for future implementation.

### Tasks

**1. Current Session Management**

*Implementation:*

- Create `frontend/auth/session.py`:
- `SessionManager` class using `dcc.Store` for session data
- `get_api_key()` - returns shared API key from config
- `get_user_id()` - returns 'default' (stub for future)
- `is_authenticated()` - always True with shared key
- Store session state in `dcc.Store(id='session-store')`

**2. Login Page Stub**

*Implementation:*

- Create `frontend/pages/login.py`:
- Simple layout with message: "Using shared API key authentication"
- Login form (disabled, for UI preview):
- Username input
- Password input
- Login button
- Note: "Multi-user authentication coming soon"
- Auto-redirect to data selection page
- Create `frontend/callbacks/auth_callbacks.py`:
- Stub callback for login (currently bypassed)
- Session initialization callback

**3. Multi-User Authentication Stubs**

*Implementation:*

- Create `frontend/auth/user_manager.py` (STUB):
- `UserManager` class with methods:
- `login(username, password)` - stub, raises NotImplementedError
- `logout()` - stub
- `register(username, password, email)` - stub
- `get_user_api_key(user_id)` - stub
- Docstrings explaining future JWT implementation
- TODO comments for integration points

**4. User-Specific Job History**

*Implementation:*

- Update `frontend/store/job_store.py`:
- Filter jobs by user_id (currently filters by 'default')
- Add `get_user_jobs(user_id)` method
- Stub for future API endpoint: `/api/v1/users/{user_id}/jobs`

**5. Role-Based UI Elements (Stubs)**

*Implementation:*

- Create `frontend/auth/permissions.py` (STUB):
- `can_train_models(user)` - returns True (stub)
- `can_delete_models(user)` - returns True (stub)
- `can_view_all_jobs(user)` - returns True (stub)
- Add conditional rendering in components:
- Show/hide delete buttons based on permissions
- Show/hide admin features
- Currently all return True, prepared for future roles

**6. Backend User Endpoints (Stubs)**

*Test First (Red):*

- `tests/integration/api/test_user_endpoints.py`:
- Test POST /api/v1/auth/login returns 501 Not Implemented
- Test POST /api/v1/auth/register returns 501 Not Implemented
- Test GET /api/v1/users/me returns 501 Not Implemented

*Implementation (Green):*

- Create `server/routers/auth.py` (STUB):
- `POST /api/v1/auth/login` - returns 501 with message "Multi-user auth not yet implemented"
- `POST /api/v1/auth/register` - returns 501
- `POST /api/v1/auth/logout` - returns 501
- `GET /api/v1/users/me` - returns 501
- Create `server/schemas/auth.py`:
- `LoginRequest`, `RegisterRequest`, `UserResponse` schemas (ready for future use)
- Update `server/routers/__init__.py`:
- Include auth router with `/auth` prefix
- Document stub status in OpenAPI

---

## Sprint 15: Advanced Features & Polish (1 week)

### Goals

Add advanced UI features, error handling, and polish for production readiness.

### Tasks

**1. Batch Prediction UI**

*Implementation:*

- Create `frontend/pages/batch_predictions.py`:
- Upload CSV with tickers (or paste list)
- Select model to use for all
- Or: Select different models per ticker (advanced)
- Date range for predictions
- "Run Batch" button
- Progress indicator for batch
- Results table with download
- Create `frontend/callbacks/batch_callbacks.py`:
- Parse ticker list
- Build batch request
- Call `PredictionService.batch_predict()`
- Track progress
- Display results table
- Export results

**2. Model Comparison Page**

*Implementation:*

- Create `frontend/pages/model_comparison.py`:
- Select multiple models (from model history)
- Side-by-side metrics comparison table
- Overlaid prediction charts
- Performance ranking
- Statistical tests (t-test for metric differences)
- Export comparison report

**3. Global Error Handling**

*Test First (Red):*

- `tests/frontend/test_error_handling.py`:
- Test API connection errors show user-friendly message
- Test 401 errors redirect to login (or show auth error)
- Test 429 rate limit shows "slow down" message
- Test 500 errors show generic error with request ID
- Test validation errors show field-specific messages

*Implementation (Green):*

- Create `frontend/utils/error_handler.py`:
- `handle_api_error(error, context)` function
- Map error codes to user messages
- Extract request_id from error responses
- Log errors to console (or Sentry if configured)
- Create `frontend/components/error_display.py`:
- `create_error_alert(error)` component factory
- dbc.Alert with appropriate color
- Dismissable alerts
- Show request ID for debugging
- Update all callbacks to use error handler

**4. Loading States & Skeletons**

*Implementation:*

- Create `frontend/components/loading.py`:
- `create_loading_spinner()` - centered spinner
- `create_skeleton_table()` - placeholder table
- `create_skeleton_chart()` - placeholder chart
- Use `dcc.Loading` components throughout
- Update all data-loading callbacks to show appropriate loading states

**5. Responsive Design**

*Implementation:*

- Update all layouts to use Bootstrap responsive grid
- Test on mobile, tablet, desktop
- Add viewport meta tags
- Adjust chart sizes for different screens
- Collapsible sidebars for mobile
- Ensure all forms work on mobile

**6. Notifications & Toasts**

*Implementation:*

- Install `dash-bootstrap-components` Toast component
- Create `frontend/components/notifications.py`:
- `show_success(message)` - green toast
- `show_error(message)` - red toast
- `show_info(message)` - blue toast
- `show_warning(message)` - yellow toast
- Add toast container to app layout
- Update callbacks to show toasts for:
- Data loaded successfully
- Pipeline started
- Pipeline completed
- Errors encountered
- Model saved
- Export completed

**7. Keyboard Shortcuts**

*Implementation:*

- Create `frontend/assets/shortcuts.js`:
- Ctrl/Cmd + S: Save configuration
- Ctrl/Cmd + Enter: Start training
- Esc: Cancel/close modals
- ?: Show keyboard shortcuts modal
- Create shortcuts modal component

---

## Sprint 16: Testing, Documentation & Deployment (1 week)

### Goals

Comprehensive testing, documentation, and deployment preparation.

### Tasks

**1. Frontend Unit Tests**

*Implementation:*

- Complete test coverage for all components:
- `tests/frontend/components/test_*.py` - all UI components
- `tests/frontend/api/test_*.py` - all service wrappers
- `tests/frontend/utils/test_*.py` - utility functions
- Target 80%+ code coverage
- Use `pytest-dash` for Dash component testing
- Mock all API calls in unit tests

**2. Integration Tests**

*Implementation:*

- `tests/frontend/integration/test_data_flow.py`:
- Test full data selection → load → preview flow
- Test configuration → pipeline execution flow
- Test results viewing flow
- `tests/frontend/integration/test_websocket.py`:
- Test WebSocket connection with real backend
- Test job progress updates end-to-end
- Test reconnection logic
- Use `pytest-asyncio` for async tests
- Mock backend with `responses` library

**3. End-to-End Tests**

*Implementation:*

- `tests/e2e/test_full_pipeline.py`:
- Test complete user journey:
- Select data → configure → train → view results
- Use Selenium or Playwright
- Test against running backend
- Verify data persistence

**4. Frontend Documentation**

*Implementation:*

- Create `frontend/README.md`:
- Setup instructions
- Environment variables
- Development server
- Testing
- Deployment
- Create `docs/FRONTEND_ARCHITECTURE.md`:
- Architecture diagram
- Component hierarchy
- State management flow
- API integration patterns
- WebSocket communication
- Create `docs/FRONTEND_DEVELOPMENT.md`:
- How to add new pages
- How to create components
- Callback patterns
- Testing guidelines
- Styling guide

**5. Docker Configuration**

*Implementation:*

- Create `frontend/Dockerfile`:
- Multi-stage build
- Production dependencies only
- Non-root user
- Health check endpoint
- Create `frontend/.dockerignore`:
- Exclude tests, .env, **pycache**
- Update root `docker-compose.yml`:
- Add frontend service
- Link to backend service
- Environment variable configuration
- Volume mounts for development

**6. Environment Configuration**

*Implementation:*

- Create `frontend/config/production.py`:
- Production-specific settings
- Disable debug mode
- Set secure cookies
- Configure logging
- Create `frontend/config/development.py`:
- Development settings
- Hot reload enabled
- Debug mode
- Detailed logging
- Update `frontend/config.py`:
- Load appropriate config based on environment

**7. Deployment Guide**

*Implementation:*

- Create `docs/DEPLOYMENT_FRONTEND.md`:
- Docker deployment instructions
- Environment variable reference
- Nginx reverse proxy configuration
- SSL/TLS setup
- Monitoring setup
- Scaling considerations
- Update main `docker-compose.yml`:
- Production configuration
- Health checks
- Restart policies
- Resource limits

**8. Performance Optimization**

*Implementation:*

- Profile Dash app for slow callbacks
- Optimize large data transfers:
- Implement pagination for large datasets
- Use data sampling for previews
- Compress WebSocket messages
- Add caching for config data
- Minimize client-side processing
- Lazy load heavy components
- Code splitting for faster initial load

---

## Integration Checklist

**Backend Changes (Non-Breaking):**

- ✅ Add WebSocket endpoints for job tracking (new feature)
- ✅ Add auth stub endpoints (501 Not Implemented)
- ✅ Ensure CORS configured for frontend domain
- ✅ Add job status publishing to Redis pub/sub
- ✅ No changes to existing API contracts
- ✅ All existing endpoints remain functional

**Frontend Features:**

- ✅ Standalone Dash application
- ✅ HTTP REST API integration
- ✅ WebSocket real-time updates
- ✅ Shared API key authentication
- ✅ Stubbed multi-user support
- ✅ Comprehensive error handling
- ✅ Responsive design
- ✅ Complete pipeline UI
- ✅ Results visualization
- ✅ EDA tools
- ✅ Docker deployment ready

**Replaces:**

- ✅ Jinja2 templates in `templates/`
- ✅ Template endpoints in `server.py` (mark as deprecated)
- ✅ Note: Keep templates for backward compatibility initially

---

## Success Criteria

By end of Sprint 16, the Dash frontend should:

- ✓ Run as standalone application on separate port
- ✓ Communicate with FastAPI backend via REST + WebSocket
- ✓ Authenticate using shared API key
- ✓ Provide full pipeline configuration UI
- ✓ Show real-time job progress with WebSocket
- ✓ Display comprehensive results and visualizations
- ✓ Include EDA tools for data exploration
- ✓ Handle errors gracefully with user-friendly messages
- ✓ Be responsive and mobile-friendly
- ✓ Have 80%+ test coverage
- ✓ Include comprehensive documentation
- ✓ Be deployable via Docker
- ✓ Support all features from original design document (adapted to REST API)
- ✓ Have stubs for future multi-user authentication
- ✓ Make NO breaking changes to backend API

---

## Migration Path

**Phase 1 (Sprints 8-12):** Build core frontend alongside existing templates
**Phase 2 (Sprints 13-14):** Feature parity with enhanced capabilities
**Phase 3 (Sprint 15-16):** Production polish and deployment
**Phase 4 (Post-launch):** Deprecate Jinja2 templates, frontend becomes primary UI

**Rollback Plan:** If issues arise, existing Jinja2 templates remain functional as fallback

### To-dos

- [ ] Complete Sprint 8: Frontend Foundation & Setup
- [ ] Complete Sprint 9: WebSocket Integration & Job Tracking
- [ ] Complete Sprint 10: Data Selection Page
- [ ] Complete Sprint 11: Preprocessing & Feature Engineering Pages
- [ ] Complete Sprint 12: Model Selection & Pipeline Execution
- [ ] Complete Sprint 13: Results Visualization & EDA
- [ ] Complete Sprint 14: User Authentication Stubs & Multi-User Support
- [ ] Complete Sprint 15: Advanced Features & Polish
- [ ] Complete Sprint 16: Testing, Documentation & Deployment