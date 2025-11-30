# celery_app.py
from celery import Celery, Task
from celery.signals import task_prerun, task_postrun
from config import get_config
import logging
from datetime import datetime
import json
import redis

logger = logging.getLogger(__name__)
config = get_config()

celery = Celery(
    __name__,
    broker=config["app"]["CELERY_BROKER_URL"],
    backend=config["app"]["CELERY_BROKER_URL"]
)

# Configure Celery
celery.conf.update(
    task_track_started=True,
    task_send_sent_event=True,
    worker_send_task_events=True,
)

# Redis client for pub/sub (shared across tasks)
redis_client = redis.from_url(
    config["app"]["CELERY_BROKER_URL"],
    decode_responses=True
)


class ProgressTask(Task):
    """
    Base task class with progress tracking.
    
    Allows tasks to update their progress percentage and current stage.
    Publishes updates to Redis pub/sub for WebSocket broadcasting.
    """
    
    def update_progress(self, progress: float, stage: str = None, message: str = None):
        """
        Update task progress.
        
        Parameters
        ----------
        progress : float
            Progress percentage (0-100)
        stage : str, optional
            Current processing stage
        message : str, optional
            Progress message
        """
        # Determine task status
        if progress >= 100:
            status = 'completed'
        elif progress > 0:
            status = 'running'
        else:
            status = 'pending'
        
        meta = {
            'progress': progress,
            'stage': stage,
            'message': message,
            'status': status,
            'updated_at': datetime.now().isoformat()
        }
        
        # Update Celery task state
        self.update_state(
            state='PROGRESS',
            meta=meta
        )
        
        # Publish to Redis pub/sub for WebSocket broadcasting
        try:
            job_id = self.request.id
            update_data = {
                'job_id': job_id,
                'status': status,
                'progress': progress,
                'stage': stage,
                'message': message,
                'updated_at': meta['updated_at']
            }
            
            channel = f'job_updates:{job_id}'
            redis_client.publish(channel, json.dumps(update_data))
            
            logger.debug(f"Published job update to {channel}: {update_data}")
        except Exception as e:
            logger.error(f"Failed to publish job update to Redis: {e}")
            # Don't fail the task if Redis publish fails


@celery.task(base=ProgressTask, bind=True)
def run_pipeline_task(self, ticker, model_type, start_date=None, end_date=None):
    """
    Run full model training pipeline as a background task.
    
    Parameters
    ----------
    ticker : str
        Stock ticker symbol
    model_type : str
        Type of model to train
    start_date : str, optional
        Training start date
    end_date : str, optional
        Training end date
        
    Returns
    -------
    dict
        Results including model_id and metrics
    """
    try:
        logger.info(f"Starting pipeline task for {ticker} with {model_type}")
        
        # Import here to avoid circular imports
        from pipeline.pipeline_runner import PipelineOrchestrator
        from config import get_config
        import uuid
        
        # Update task metadata
        started_at = datetime.now().isoformat()
        self.update_state(
            state='STARTED',
            meta={
                'ticker': ticker,
                'model_type': model_type,
                'started_at': started_at
            }
        )
        
        # Publish job started event to Redis
        try:
            redis_client.publish(
                f'job_updates:{self.request.id}',
                json.dumps({
                    'job_id': self.request.id,
                    'status': 'started',
                    'progress': 0,
                    'stage': 'initializing',
                    'message': f'Starting pipeline for {ticker}',
                    'ticker': ticker,
                    'model_type': model_type,
                    'updated_at': started_at
                })
            )
        except Exception as e:
            logger.error(f"Failed to publish job started event: {e}")
        
        # Initialize orchestrator
        config = get_config()
        orchestrator = PipelineOrchestrator(config)
        
        # Update config with task parameters
        orchestrator.config["app"]["TICKER"] = ticker
        if start_date:
            orchestrator.config["app"]["START_DATE"] = start_date
        if end_date:
            orchestrator.config["app"]["END_DATE"] = end_date
        
        # Stage 1: Data Loading (0-20%)
        self.update_progress(0, stage="data_loading", message="Loading raw data")
        raw_df = orchestrator.load_data(
            ticker=ticker,
            start_date=start_date,
            end_date=end_date
        )
        self.update_progress(20, stage="data_loading", message="Data loaded successfully")
        
        # Stage 2: Preprocessing (20-40%)
        self.update_progress(20, stage="preprocessing", message="Running preprocessing pipeline")
        preprocessed_df = orchestrator.run_preprocessing()
        self.update_progress(40, stage="preprocessing", message="Preprocessing completed")
        
        # Stage 3: Feature Engineering (40-60%)
        self.update_progress(40, stage="feature_engineering", message="Generating features")
        features_df = orchestrator.run_feature_engineering()
        self.update_progress(60, stage="feature_engineering", message="Feature engineering completed")
        
        # Stage 4: Model Training (60-85%)
        self.update_progress(60, stage="training", message=f"Training {model_type} model")
        model = orchestrator.train_model()
        self.update_progress(85, stage="training", message="Model training completed")
        
        # Stage 5: Evaluation (85-100%)
        self.update_progress(85, stage="evaluation", message="Evaluating model")
        evaluation_results = orchestrator.evaluate_model()
        self.update_progress(100, stage="completed", message="Pipeline completed successfully")
        
        # Generate model ID
        model_id = f"model_{uuid.uuid4().hex[:12]}"
        
        # Return results
        return {
            'model_id': model_id,
            'ticker': ticker,
            'model_type': model_type,
            'metrics': evaluation_results,
            'completed_at': datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Pipeline task failed: {str(e)}", exc_info=True)
        
        failed_at = datetime.now().isoformat()
        
        # Update state to failed with error info
        self.update_state(
            state='FAILURE',
            meta={
                'error': str(e),
                'error_type': type(e).__name__,
                'failed_at': failed_at
            }
        )
        
        # Publish failure event to Redis
        try:
            redis_client.publish(
                f'job_updates:{self.request.id}',
                json.dumps({
                    'job_id': self.request.id,
                    'status': 'failed',
                    'progress': 0,
                    'stage': 'failed',
                    'message': f'Pipeline failed: {str(e)}',
                    'error': str(e),
                    'error_type': type(e).__name__,
                    'updated_at': failed_at
                })
            )
        except Exception as pub_error:
            logger.error(f"Failed to publish job failure event: {pub_error}")
        
        raise


@task_prerun.connect
def task_prerun_handler(sender=None, task_id=None, task=None, args=None, kwargs=None, **other_kwargs):
    """Log when a task starts."""
    logger.info(f"Task {task.name} [{task_id}] started with args={args}, kwargs={kwargs}")


@task_postrun.connect
def task_postrun_handler(sender=None, task_id=None, task=None, args=None, kwargs=None, retval=None, state=None, **other_kwargs):
    """Log when a task completes."""
    logger.info(f"Task {task.name} [{task_id}] completed with state={state}")

