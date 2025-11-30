"""Repository for model run, prediction, and metric data."""
from datetime import date, datetime
from typing import Optional, Dict, List
import pandas as pd
from sqlalchemy.orm import joinedload
import logging

from data.db.models import ModelRun, Prediction, Metric
from data.repositories.base_repository import BaseRepository
from utils.query_cache import get_cache

logger = logging.getLogger(__name__)


class ModelRepository(BaseRepository):
    """Repository for managing model runs, predictions, and metrics."""
    
    def __init__(self, session):
        """Initialize repository with session and cache."""
        super().__init__(session)
        self.cache = get_cache()
    
    def create_model_run(
        self,
        ticker: str,
        model_type: str,
        start_date: date,
        end_date: date,
        config_hash: str,
        hyperparameters: Optional[Dict] = None,
        feature_names: Optional[List[str]] = None,
        status: str = 'pending'
    ) -> int:
        """
        Create a new model run record.
        
        Args:
            ticker: Stock ticker symbol
            model_type: Type of model (e.g., 'LSTM', 'RandomForest')
            start_date: Training data start date
            end_date: Training data end date
            config_hash: Hash of configuration used
            hyperparameters: Model hyperparameters
            feature_names: List of features used
            status: Initial status
            
        Returns:
            Model run ID
        """
        model_run = ModelRun(
            ticker=ticker,
            model_type=model_type,
            start_date=start_date,
            end_date=end_date,
            config_hash=config_hash,
            hyperparameters=hyperparameters,
            feature_names=feature_names,
            status=status
        )
        
        self.session.add(model_run)
        self.session.flush()
        
        return model_run.id
    
    def update_model_run_status(
        self,
        model_run_id: int,
        status: str,
        model_path: Optional[str] = None,
        error_message: Optional[str] = None
    ) -> None:
        """
        Update model run status and optionally set model path or error.
        
        Args:
            model_run_id: Model run ID
            status: New status ('pending', 'training', 'completed', 'failed')
            model_path: Path to saved model file
            error_message: Error message if failed
        """
        model_run = self.session.query(ModelRun).get(model_run_id)
        
        if not model_run:
            raise ValueError(f"Model run {model_run_id} not found")
        
        model_run.status = status
        
        if model_path:
            model_run.model_path = model_path
        
        if error_message:
            model_run.error_message = error_message
        
        if status == 'completed':
            model_run.completed_at = datetime.utcnow()
        
        self.session.flush()
    
    def get_model_run(self, model_run_id: int, with_relationships: bool = False) -> Optional[ModelRun]:
        """
        Get a model run by ID.
        
        Args:
            model_run_id: Model run ID
            with_relationships: If True, eagerly load predictions and metrics
            
        Returns:
            ModelRun instance or None
        """
        query = self.session.query(ModelRun)
        
        if with_relationships:
            # Use eager loading to prevent N+1 queries
            query = query.options(
                joinedload(ModelRun.predictions),
                joinedload(ModelRun.metrics)
            )
        
        return query.filter(ModelRun.id == model_run_id).first()
    
    def get_model_runs_by_ticker(
        self,
        ticker: str,
        model_type: Optional[str] = None,
        status: Optional[str] = None,
        limit: Optional[int] = None,
        with_relationships: bool = False
    ) -> List[ModelRun]:
        """
        Get all model runs for a ticker with pagination support.
        
        Args:
            ticker: Stock ticker symbol
            model_type: Filter by model type
            status: Filter by status
            limit: Maximum number of results
            with_relationships: If True, eagerly load predictions and metrics
            
        Returns:
            List of ModelRun instances
        """
        query = self.session.query(ModelRun).filter(ModelRun.ticker == ticker)
        
        if model_type:
            query = query.filter(ModelRun.model_type == model_type)
        if status:
            query = query.filter(ModelRun.status == status)
        
        if with_relationships:
            # Use eager loading to prevent N+1 queries
            query = query.options(
                joinedload(ModelRun.predictions),
                joinedload(ModelRun.metrics)
            )
        
        query = query.order_by(ModelRun.created_at.desc())
        
        if limit:
            query = query.limit(limit)
        
        return query.all()
    
    def save_predictions(
        self,
        model_run_id: int,
        predictions_df: pd.DataFrame
    ) -> int:
        """
        Save prediction data for a model run.
        
        Args:
            model_run_id: Model run ID
            predictions_df: DataFrame with columns: date, predicted_value, 
                          and optionally: actual_value, lower_bound, upper_bound
            
        Returns:
            Number of predictions saved
        """
        if 'date' not in predictions_df.columns:
            if isinstance(predictions_df.index, pd.DatetimeIndex):
                predictions_df = predictions_df.reset_index()
                predictions_df.rename(columns={'index': 'date'}, inplace=True)
            else:
                raise ValueError("DataFrame must have 'date' column")
        
        # Convert date column to date type
        predictions_df['date'] = pd.to_datetime(predictions_df['date']).dt.date
        
        records = []
        for _, row in predictions_df.iterrows():
            prediction = Prediction(
                model_run_id=model_run_id,
                date=row['date'],
                predicted_value=row['predicted_value'],
                actual_value=row.get('actual_value'),
                lower_bound=row.get('lower_bound'),
                upper_bound=row.get('upper_bound')
            )
            records.append(prediction)
        
        self.session.bulk_save_objects(records)
        self.session.flush()
        
        return len(records)
    
    def get_predictions(
        self,
        model_run_id: int,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> pd.DataFrame:
        """
        Get predictions for a model run with caching.
        
        Args:
            model_run_id: Model run ID
            start_date: Start date filter
            end_date: End date filter
            
        Returns:
            DataFrame with predictions
        """
        # Try cache first
        cache_key = f"predictions:{model_run_id}:{start_date}:{end_date}"
        cached_df = self.cache.get(cache_key)
        if cached_df is not None:
            logger.debug(f"Cache hit for predictions: model_run {model_run_id}")
            return cached_df
        
        query = self.session.query(Prediction).filter(
            Prediction.model_run_id == model_run_id
        )
        
        if start_date:
            query = query.filter(Prediction.date >= start_date)
        if end_date:
            query = query.filter(Prediction.date <= end_date)
        
        query = query.order_by(Prediction.date)
        
        results = query.all()
        
        if not results:
            return pd.DataFrame()
        
        # More efficient list comprehension
        data = [{
            'date': record.date,
            'predicted_value': record.predicted_value,
            'actual_value': record.actual_value,
            'lower_bound': record.lower_bound,
            'upper_bound': record.upper_bound,
        } for record in results]
        
        df = pd.DataFrame(data)
        df.set_index('date', inplace=True)
        
        # Cache predictions (longer TTL since they don't change)
        self.cache.set(cache_key, df, ttl=7200)  # 2 hours
        
        return df
    
    def save_metrics(
        self,
        model_run_id: int,
        metrics: Dict[str, float],
        dataset_type: str = 'test'
    ) -> int:
        """
        Save evaluation metrics for a model run.
        
        Args:
            model_run_id: Model run ID
            metrics: Dictionary of metric_name -> metric_value
            dataset_type: Type of dataset ('train', 'validation', 'test')
            
        Returns:
            Number of metrics saved
        """
        records = []
        for metric_name, metric_value in metrics.items():
            metric = Metric(
                model_run_id=model_run_id,
                metric_name=metric_name,
                metric_value=metric_value,
                dataset_type=dataset_type
            )
            records.append(metric)
        
        self.session.bulk_save_objects(records)
        self.session.flush()
        
        return len(records)
    
    def get_metrics(
        self,
        model_run_id: int,
        dataset_type: Optional[str] = None
    ) -> Dict[str, float]:
        """
        Get metrics for a model run.
        
        Args:
            model_run_id: Model run ID
            dataset_type: Filter by dataset type
            
        Returns:
            Dictionary of metric_name -> metric_value
        """
        query = self.session.query(Metric).filter(
            Metric.model_run_id == model_run_id
        )
        
        if dataset_type:
            query = query.filter(Metric.dataset_type == dataset_type)
        
        results = query.all()
        
        return {record.metric_name: record.metric_value for record in results}
    
    def delete_model_run(self, model_run_id: int) -> bool:
        """
        Delete a model run (cascades to predictions and metrics).
        
        Args:
            model_run_id: Model run ID
            
        Returns:
            True if deleted, False if not found
        """
        model_run = self.session.query(ModelRun).get(model_run_id)
        
        if not model_run:
            return False
        
        self.session.delete(model_run)
        self.session.flush()
        
        return True

