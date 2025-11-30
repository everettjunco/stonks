# server.py
import os
import logging
from typing import List, Optional
from fastapi import FastAPI, HTTPException, Request, Form, Depends
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from prometheus_fastapi_instrumentator import Instrumentator

from config import get_config
from pipeline.pipeline_runner import PipelineOrchestrator
from server.auth import limiter, get_api_key, get_rate_limit_for_endpoint, is_public_endpoint
from server.routers import api_v1_router
from server.errors import (
    APIException,
    api_exception_handler,
    validation_exception_handler,
    generic_exception_handler,
    http_exception_handler
)
from server.middleware import (
    RequestIDMiddleware,
    LoggingMiddleware,
    SecurityHeadersMiddleware
)
from server.health import router as health_router
from server.metrics import router as metrics_router
from server.websocket import get_websocket_manager, init_websocket, shutdown_websocket

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - [%(request_id)s] - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

# Initialize app and config
config = get_config()

app = FastAPI(
    title="Stonks API",
    description="Stock prediction API with ML models",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"]
)


# WebSocket startup and shutdown events
@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    logger.info("Application startup: Initializing WebSocket manager")
    await init_websocket(app)


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup services on shutdown"""
    logger.info("Application shutdown: Cleaning up WebSocket manager")
    await shutdown_websocket(app)

# Add custom middleware (order matters - earlier middleware wraps later ones)
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(LoggingMiddleware)
app.add_middleware(RequestIDMiddleware)

# Add rate limiting
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Add custom exception handlers
app.add_exception_handler(APIException, api_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(HTTPException, http_exception_handler)
app.add_exception_handler(Exception, generic_exception_handler)

# Include routers
app.include_router(api_v1_router)
app.include_router(health_router)
app.include_router(metrics_router)

# Mount WebSocket ASGI app
ws_manager = get_websocket_manager()
app.mount("/ws", ws_manager.get_asgi_app())

# Initialize Prometheus metrics instrumentation
Instrumentator().instrument(app).expose(app, endpoint="/metrics/prometheus")

# Setup templates and static directories
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Thread-safe orchestrator creation per-request
# Global orchestrator removed to prevent state sharing between requests
def get_orchestrator() -> PipelineOrchestrator:
    """
    Dependency function to create a new orchestrator for each request.
    
    This ensures thread safety and prevents state leakage between concurrent requests.
    In future sprints, this will use session IDs and Redis for state persistence.
    """
    return PipelineOrchestrator(config)

@app.get("/test")
def test():
    return {"message": "Hello"}

# Health check endpoint is now handled by health_router
# (Removed duplicate - using server.health module instead)

@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    # Simple landing page
    return templates.TemplateResponse("base.html", {"request": request, "title": "Home"})

@app.get("/select_data", response_class=HTMLResponse)
def select_data_form(request: Request):
    # Example: retrieve tickers and models from config
    # Suppose available tickers are listed under data_sources->AVAILABLE_SERIES
    available_tickers = config["data_sources"].get("AVAILABLE_SERIES", [])
    available_models = config["models"].get("AVAILABLE_MODELS", [])
    
    return templates.TemplateResponse("select_data.html", {
        "request": request,
        "available_tickers": available_tickers,
        "available_models": available_models
    })

@app.post("/select_data", response_class=HTMLResponse)
def select_data_post(
    request: Request,
    ticker: str = Form(...),
    model_type: str = Form(...),
    start_date: Optional[str] = Form(None),
    end_date: Optional[str] = Form(None),
    orchestrator: PipelineOrchestrator = Depends(get_orchestrator)
):
    # Update config or orchestrator state if needed
    # For demonstration, let's just call load_data
    # If model_type is user-selected, you might store it:
    orchestrator.config["app"]["TICKER"] = ticker
    
    if start_date:
        orchestrator.config["app"]["START_DATE"] = start_date
    if end_date:
        orchestrator.config["app"]["END_DATE"] = end_date
    
    # If the user selects a model:
    # We can store it in user_overrides:
    orchestrator.config["user_overrides"] = {"selected_model": model_type}
    
    # Load data
    raw_df = orchestrator.load_data(
        ticker=ticker,
        start_date=start_date,
        end_date=end_date
    )
    
    return HTMLResponse(f"""
    <html><body>
    <h1>Data Loaded</h1>
    <p>Raw data shape: {raw_df.shape}</p>
    <p><a href="/run_preprocessing">Proceed to Preprocessing</a></p>
    </body></html>
    """)

@app.get("/run_preprocessing", response_class=HTMLResponse)
def run_preprocessing(request: Request):
    preprocessing_steps = config["app"].get("preprocessing_pipeline_steps", [])
    return templates.TemplateResponse("preprocessing.html", {
        "request": request,
        "preprocessing_steps": preprocessing_steps
    })

@app.post("/run_preprocessing", response_class=HTMLResponse)
@limiter.limit(get_rate_limit_for_endpoint("/run_preprocessing"))
def run_preprocessing_post(
    request: Request,
    orchestrator: PipelineOrchestrator = Depends(get_orchestrator)
):
    preprocessed_df = orchestrator.run_preprocessing()
    
    return HTMLResponse(f"""
    <html><body>
    <h1>Preprocessing Completed</h1>
    <p>Preprocessed data shape: {preprocessed_df.shape}</p>
    <p><a href="/run_feature_engineering">Proceed to Feature Engineering</a></p>
    </body></html>
    """)

@app.get("/run_feature_engineering", response_class=HTMLResponse)
def run_feature_engineering(request: Request):
    feature_pipeline_steps = config["app"].get("feature_pipeline_steps", [])
    return templates.TemplateResponse("feature_engineering.html", {
        "request": request,
        "feature_pipeline_steps": feature_pipeline_steps
    })

@app.post("/run_feature_engineering", response_class=HTMLResponse)
@limiter.limit("10/minute")
def run_feature_engineering_post(
    request: Request,
    orchestrator: PipelineOrchestrator = Depends(get_orchestrator)
):
    final_features_df = orchestrator.run_feature_engineering()
    
    return HTMLResponse(f"""
    <html><body>
    <h1>Feature Engineering Completed</h1>
    <p>Final features shape: {final_features_df.shape}</p>
    <p><a href="/train_model">Proceed to Model Training</a></p>
    </body></html>
    """)

@app.get("/train_model", response_class=HTMLResponse)
def train_model(
    request: Request,
    orchestrator: PipelineOrchestrator = Depends(get_orchestrator)
):
    user_overrides = orchestrator.config.get("user_overrides", {})
    selected_model_type = user_overrides.get("selected_model", orchestrator.config["models"].get("DEFAULT_MODEL", "lstm"))
    model_pipeline_steps = orchestrator.config["app"].get("model_pipeline_steps", [])
    
    return templates.TemplateResponse("train_model.html", {
        "request": request,
        "selected_model_type": selected_model_type,
        "model_pipeline_steps": model_pipeline_steps
    })

@app.post("/train_model", response_class=HTMLResponse)
@limiter.limit(get_rate_limit_for_endpoint("/train_model"))
def train_model_post(
    request: Request,
    orchestrator: PipelineOrchestrator = Depends(get_orchestrator)
):
    model = orchestrator.train_model()
    
    return HTMLResponse(f"""
    <html><body>
    <h1>Model Trained</h1>
    <p>Model type: {orchestrator.config["user_overrides"].get("selected_model","not specified")}</p>
    <p><a href="/evaluate_model">Proceed to Evaluation</a></p>
    </body></html>
    """)

@app.get("/evaluate_model", response_class=HTMLResponse)
def evaluate_model(
    request: Request,
    orchestrator: PipelineOrchestrator = Depends(get_orchestrator)
):
    model_pipeline_steps = orchestrator.config["app"].get("model_pipeline_steps", [])
    evaluation_metrics = []
    evaluation_steps = []
    
    # Extract evaluation step details
    for step in model_pipeline_steps:
        if step["name"] == "EvaluationStep":
            evaluation_steps.append(step)
            metrics = step.get("params", {}).get("metrics", [])
            evaluation_metrics.extend(metrics)
    
    return templates.TemplateResponse("evaluate_model.html", {
        "request": request,
        "evaluation_steps": evaluation_steps,
        "evaluation_metrics": evaluation_metrics
    })

@app.post("/evaluate_model", response_class=HTMLResponse)
@limiter.limit(get_rate_limit_for_endpoint("/evaluate_model"))
def evaluate_model_post(
    request: Request,
    orchestrator: PipelineOrchestrator = Depends(get_orchestrator)
):
    evaluation_results = orchestrator.evaluate_model()
    summary_path = evaluation_results.get("summary_path")
    predictions_path = evaluation_results.get("predictions_path")
    
    return HTMLResponse(f"""
    <html><body>
    <h1>Evaluation Completed</h1>
    <p>Summary saved at: {summary_path}</p>
    <p>Predictions saved at: {predictions_path}</p>
    <p><a href="/plot">View Plots and Metrics</a></p>
    </body></html>
    """)

@app.get("/plot", response_class=HTMLResponse)
def plot_page(request: Request):
    import pandas as pd
    import json
    
    predictions_path = config["app"].get("PREDICTIONS_PATH", "./results/predictions.csv")
    summary_path = config["app"].get("SUMMARY_PATH", "./results/summary.json")
    
    if not os.path.exists(predictions_path):
        return HTMLResponse("<h1>No predictions found. Run the pipeline first.</h1>", status_code=200)
    
    summary_data = {}
    if os.path.exists(summary_path):
        with open(summary_path, "r") as f:
            summary_data = json.load(f)
    
    # If you have a final_metrics.csv or similar metrics file, load it:
    final_metrics_records = []
    final_columns = []
    if os.path.exists("final_metrics.csv"):
        final_metrics_df = pd.read_csv("final_metrics.csv")
        final_metrics_records = final_metrics_df.to_dict('records')
        final_columns = final_metrics_df.columns.tolist()
    
    return templates.TemplateResponse("plot.html", {
        "request": request,
        "summary_data": summary_data,
        "final_metrics": final_metrics_records,
        "final_columns": final_columns
    })

@app.get("/final_summary", response_class=HTMLResponse)
def final_summary(
    request: Request,
    orchestrator: PipelineOrchestrator = Depends(get_orchestrator)
):
    # Gather info from orchestrator.config and pipeline steps
    preprocessing_steps = orchestrator.config["app"].get("preprocessing_pipeline_steps", [])
    feature_pipeline_steps = orchestrator.config["app"].get("feature_pipeline_steps", [])
    model_pipeline_steps = orchestrator.config["app"].get("model_pipeline_steps", [])
    
    # If you have final_metrics.csv loaded somewhere, or summary_data in state:
    final_metrics_records = []
    final_columns = []
    metrics_path = "final_metrics.csv"
    if os.path.exists(metrics_path):
        import pandas as pd
        final_metrics_df = pd.read_csv(metrics_path)
        final_metrics_records = final_metrics_df.to_dict('records')
        final_columns = final_metrics_df.columns.tolist()
    
    return templates.TemplateResponse("final_summary.html", {
        "request": request,
        "config": orchestrator.config,
        "preprocessing_steps": preprocessing_steps,
        "feature_pipeline_steps": feature_pipeline_steps,
        "model_pipeline_steps": model_pipeline_steps,
        "final_metrics": final_metrics_records,
        "final_columns": final_columns
    })

@app.get("/plot_data")
@limiter.limit(get_rate_limit_for_endpoint("/plot_data"))
def plot_data(request: Request, start: Optional[str] = None, end: Optional[str] = None):
    import pandas as pd
    import numpy as np
    
    predictions_path = config["app"].get("PREDICTIONS_PATH", "./results/predictions.csv")
    
    if not os.path.exists(predictions_path):
        raise HTTPException(status_code=404, detail="Predictions not found")
    
    df = pd.read_csv(predictions_path)
    
    # Check for required columns
    if 'Date' not in df.columns or 'Predicted' not in df.columns:
        raise HTTPException(status_code=500, detail="Predictions file missing 'Date' or 'Predicted' column.")
    
    # If Actual doesn't exist, try Close
    if 'Actual' not in df.columns:
        if 'Close' in df.columns:
            df.rename(columns={'Close': 'Actual'}, inplace=True)
        else:
            raise HTTPException(status_code=500, detail="No 'Actual' or 'Close' column found in predictions.")
    
    df['Date'] = pd.to_datetime(df['Date'])
    
    if start:
        df = df[df['Date'] >= pd.to_datetime(start)]
    if end:
        df = df[df['Date'] <= pd.to_datetime(end)]
    
    df.replace([np.inf, -np.inf], np.nan, inplace=True)
    df['Predicted'] = df['Predicted'].ffill()
    df.dropna(subset=['Actual', 'Predicted'], inplace=True)
    
    actual = df['Actual'].astype(float).tolist()
    predicted = df['Predicted'].astype(float).tolist()
    dates = df['Date'].dt.strftime('%Y-%m-%d').tolist()
    
    # Replace non-finite values if any remain
    actual = [0.0 if (np.isnan(x) or np.isinf(x)) else x for x in actual]
    predicted = [0.0 if (np.isnan(x) or np.isinf(x)) else x for x in predicted]
    
    return {
        "dates": dates,
        "actual": actual,
        "predicted": predicted
    }

@app.get("/predict")
def predict(orchestrator: PipelineOrchestrator = Depends(get_orchestrator)):
    """
    If you want an endpoint to do predictions after model training:
    Here you would load model from orchestrator.state if available.
    """
    model_instance = orchestrator.state.get("trained_model")
    if model_instance is None:
        raise HTTPException(status_code=400, detail="No model found. Run the pipeline first.")
    
    # Example of doing a dummy prediction:
    return {"prediction": "This is where you'd run model_instance.predict(X) on input data."}

