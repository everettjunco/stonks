"""
Integration test for full model pipeline.

Tests the complete flow:
- Data splitting
- Model pipeline execution
- Cross-validation
- Hyperparameter tuning
- Final training
- Evaluation
- Model versioning

This ensures all components work together end-to-end.
"""
import pytest
import numpy as np
import pandas as pd
from datetime import date
import hashlib
import tempfile
import os

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from data.db.models import Base
from data.repositories.model_repository import ModelRepository
from modeling.models.random_forest_model import RandomForestModel
from modeling.pipeline.model_pipeline import ModelPipeline
from modeling.model_evaluator import ModelEvaluator
from modeling.cross_validator import CrossValidator
from data.splitting import TimeSeriesSplitter


@pytest.fixture
def db_session():
    """Create a test database session."""
    test_db_url = "sqlite:///:memory:"
    engine = create_engine(test_db_url)
    Base.metadata.create_all(bind=engine)
    
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = SessionLocal()
    
    yield session
    
    session.close()
    engine.dispose()


@pytest.fixture
def model_repo(db_session):
    """Create a ModelRepository instance."""
    return ModelRepository(db_session)


@pytest.fixture
def sample_data():
    """Generate sample time series data."""
    np.random.seed(42)
    
    # Generate dates
    dates = pd.date_range('2020-01-01', periods=200, freq='D')
    
    # Generate features
    n_samples = len(dates)
    features = pd.DataFrame({
        'feature_1': np.cumsum(np.random.randn(n_samples)),
        'feature_2': np.sin(np.arange(n_samples) * 0.1),
        'feature_3': np.random.randn(n_samples),
        'feature_4': np.random.randn(n_samples),
        'feature_5': np.random.randn(n_samples)
    }, index=dates)
    
    # Generate target (correlated with features)
    target = (
        0.5 * features['feature_1'] +
        2.0 * features['feature_2'] +
        0.3 * features['feature_3'] +
        np.random.randn(n_samples) * 0.5
    )
    
    return features, target


class TestEndToEndPipeline:
    """Test complete pipeline from data to trained model."""
    
    def test_full_pipeline_random_forest(self, sample_data, model_repo, db_session):
        """Test complete pipeline with RandomForest model."""
        features, target = sample_data
        
        # Step 1: Split data using TimeSeriesSplitter
        splitter = TimeSeriesSplitter(train_ratio=0.7, val_ratio=0.15, test_ratio=0.15)
        
        # Combine features and target for splitting
        data = features.copy()
        data['target'] = target
        
        train_data, val_data, test_data = splitter.split(data)
        
        # Separate features and target
        X_train = train_data.drop('target', axis=1).values
        y_train = train_data['target'].values
        X_val = val_data.drop('target', axis=1).values
        y_val = val_data['target'].values
        X_test = test_data.drop('target', axis=1).values
        y_test = test_data['target'].values
        
        # Verify split sizes
        assert len(X_train) > len(X_val)
        assert len(X_train) > len(X_test)
        
        # Step 2: Create model run record
        config_hash = hashlib.sha256(b"test_config").hexdigest()
        model_run_id = model_repo.create_model_run(
            ticker="TEST",
            model_type="RandomForest",
            start_date=date(2020, 1, 1),
            end_date=date(2020, 7, 18),
            config_hash=config_hash,
            hyperparameters={'n_estimators': 10, 'random_state': 42},
            feature_names=list(features.columns),
            status='training'
        )
        
        db_session.commit()
        
        # Step 3: Train model
        import logging
        logger = logging.getLogger(__name__)
        config = {"app": {"DEBUG": False}}
        model = RandomForestModel(config, logger, n_estimators=10, random_state=42)
        model.fit(X_train, y_train)
        
        # Step 4: Make predictions
        y_pred_train = model.predict(X_train)
        y_pred_val = model.predict(X_val)
        y_pred_test = model.predict(X_test)
        
        # Step 5: Evaluate model
        evaluator = ModelEvaluator(['mae', 'rmse', 'r2', 'mda'])
        
        train_metrics = evaluator.evaluate(y_train, y_pred_train)
        val_metrics = evaluator.evaluate(y_val, y_pred_val)
        test_metrics = evaluator.evaluate(y_test, y_pred_test)
        
        # Step 6: Save metrics to database
        model_repo.save_metrics(model_run_id, train_metrics, 'train')
        model_repo.save_metrics(model_run_id, val_metrics, 'validation')
        model_repo.save_metrics(model_run_id, test_metrics, 'test')
        
        db_session.commit()
        
        # Step 7: Save predictions to database
        predictions_df = pd.DataFrame({
            'date': test_data.index,
            'predicted_value': y_pred_test,
            'actual_value': y_test
        })
        
        model_repo.save_predictions(model_run_id, predictions_df)
        db_session.commit()
        
        # Step 8: Save model artifact
        with tempfile.TemporaryDirectory() as tmpdir:
            model_path = os.path.join(tmpdir, f'model_{model_run_id}.joblib')
            model.save(model_path)
            
            # Update model run with path
            model_repo.update_model_run_status(
                model_run_id,
                'completed',
                model_path=model_path
            )
            db_session.commit()
        
        # Verify everything was saved
        model_run = model_repo.get_model_run(model_run_id)
        assert model_run.status == 'completed'
        
        retrieved_metrics = model_repo.get_metrics(model_run_id, 'test')
        assert 'MAE' in retrieved_metrics
        assert 'RMSE' in retrieved_metrics
        
        retrieved_predictions = model_repo.get_predictions(model_run_id)
        assert len(retrieved_predictions) == len(y_test)


class TestCrossValidation:
    """Test cross-validation in pipeline."""
    
    def test_cross_validation_random_forest(self, sample_data):
        """Test cross-validation with RandomForest."""
        features, target = sample_data
        
        X = features.values[:140]  # Use first 140 samples for CV
        y = target.values[:140]
        
        # Create cross-validator
        cv = CrossValidator(n_splits=3)
        
        # Define scoring function
        from modeling.metrics_registry import METRICS_MAP
        cv.scoring_function = METRICS_MAP['mse']
        
        # Run cross-validation
        config = {"app": {"DEBUG": False}}
        avg_score, fold_scores = cv.run_cv_with_details(
            RandomForestModel,
            config,
            X,
            y,
            {'n_estimators': 10, 'random_state': 42}
        )
        
        # Verify results
        assert len(fold_scores) == 3
        assert avg_score == np.mean(fold_scores)
        assert all(score >= 0 for score in fold_scores)  # MSE is non-negative


class TestHyperparameterTuning:
    """Test hyperparameter tuning in pipeline."""
    
    def test_hyperparameter_tuning_integration(self, sample_data):
        """Test hyperparameter tuning with real model."""
        features, target = sample_data
        
        X_train = features.values[:120]
        y_train = target.values[:120]
        
        # Create tuning step
        from modeling.pipeline.steps.hyperparameter_tuning import HyperparameterTuningStep
        
        param_grid = {
            'n_estimators': [5, 10, 20],
            'random_state': [42]
        }
        
        tuner = HyperparameterTuningStep(
            search_method='grid',
            param_grid=param_grid,
            scoring_metric='mse',
            cv_splits=3
        )
        
        # Run tuning
        config = {"app": {"DEBUG": False}}
        model = RandomForestModel(config)
        
        result = tuner.run(model, X_train, y_train)
        
        # Verify results
        assert 'best_params' in result
        assert 'best_score' in result
        assert 'n_combinations' in result
        
        assert result['n_combinations'] == 3  # 3 n_estimators values
        assert result['best_params']['n_estimators'] in [5, 10, 20]
        assert result['best_score'] >= 0  # MSE is non-negative


class TestFullModelPipelineSteps:
    """Test ModelPipeline with multiple steps."""
    
    def test_pipeline_with_cv_and_training(self, sample_data):
        """Test pipeline with cross-validation and final training."""
        features, target = sample_data
        
        X_train = features.values[:120]
        y_train = target.values[:120]
        X_val = features.values[120:150]
        y_val = target.values[120:150]
        
        # Create pipeline with steps
        steps_config = [
            {
                "name": "CrossValidationStep",
                "params": {
                    "n_splits": 3
                }
            },
            {
                "name": "FinalTrainingStep",
                "params": {}
            },
            {
                "name": "EvaluationStep",
                "params": {
                    "metrics": ["mae", "rmse"]
                }
            }
        ]
        
        pipeline = ModelPipeline(steps_config)
        
        # Create model
        import logging
        logger = logging.getLogger(__name__)
        config = {"app": {"DEBUG": False}}
        model = RandomForestModel(config, logger, n_estimators=10, random_state=42)
        
        # Run pipeline
        trained_model = pipeline.run(model, X_train, y_train, X_val, y_val)
        
        # Verify model is trained
        assert trained_model.model is not None
        
        # Should be able to make predictions
        predictions = trained_model.predict(X_val)
        assert len(predictions) == len(y_val)


class TestTimeSeriesSplitting:
    """Test time series splitting maintains temporal order."""
    
    def test_time_series_split_chronological(self, sample_data):
        """Test that splits maintain chronological order."""
        features, target = sample_data
        
        data = features.copy()
        data['target'] = target
        
        splitter = TimeSeriesSplitter(train_ratio=0.6, val_ratio=0.2, test_ratio=0.2)
        train, val, test = splitter.split(data)
        
        # Verify chronological order
        assert train.index.max() < val.index.min()
        assert val.index.max() < test.index.min()
        
        # Verify no overlap
        assert len(set(train.index) & set(val.index)) == 0
        assert len(set(val.index) & set(test.index)) == 0
        assert len(set(train.index) & set(test.index)) == 0
    
    def test_time_series_split_with_gap(self, sample_data):
        """Test time series split with gap between sets."""
        features, target = sample_data
        
        data = features.copy()
        data['target'] = target
        
        splitter = TimeSeriesSplitter(
            train_ratio=0.6,
            val_ratio=0.2,
            test_ratio=0.2,
            gap=5  # 5-day gap between sets
        )
        
        train, val, test = splitter.split(data)
        
        # Verify gaps exist
        assert (val.index.min() - train.index.max()).days >= 5
        assert (test.index.min() - val.index.max()).days >= 5


class TestModelVersioning:
    """Test model versioning and metadata tracking."""
    
    def test_model_versioning_workflow(self, sample_data, model_repo, db_session):
        """Test complete model versioning workflow."""
        features, target = sample_data
        
        X_train = features.values[:120]
        y_train = target.values[:120]
        
        # Create multiple model runs
        model_run_ids = []
        
        for n_estimators in [10, 20, 50]:
            config_data = f"n_estimators={n_estimators}".encode()
            config_hash = hashlib.sha256(config_data).hexdigest()
            
            model_run_id = model_repo.create_model_run(
                ticker="TEST",
                model_type="RandomForest",
                start_date=date(2020, 1, 1),
                end_date=date(2020, 5, 1),
                config_hash=config_hash,
                hyperparameters={'n_estimators': n_estimators, 'random_state': 42}
            )
            
            model_run_ids.append(model_run_id)
        
        db_session.commit()
        
        # Verify all runs created
        assert len(model_run_ids) == 3
        assert len(set(model_run_ids)) == 3  # All unique
        
        # Retrieve by ticker
        runs = model_repo.get_model_runs_by_ticker("TEST")
        assert len(runs) == 3
    
    def test_model_comparison(self, sample_data, model_repo, db_session):
        """Test comparing multiple model versions."""
        features, target = sample_data
        
        # Split data
        X_train = features.values[:120]
        y_train = target.values[:120]
        X_test = features.values[150:]
        y_test = target.values[150:]
        
        # Train multiple models with different hyperparameters
        model_configs = [
            {'n_estimators': 5, 'random_state': 42},
            {'n_estimators': 20, 'random_state': 42},
        ]
        
        import logging
        logger = logging.getLogger(__name__)
        config = {"app": {"DEBUG": False}}
        results = []
        
        for hyperparams in model_configs:
            # Create model run
            config_hash = hashlib.sha256(str(hyperparams).encode()).hexdigest()
            model_run_id = model_repo.create_model_run(
                ticker="TEST",
                model_type="RandomForest",
                start_date=date(2020, 1, 1),
                end_date=date(2020, 7, 18),
                config_hash=config_hash,
                hyperparameters=hyperparams
            )
            
            # Train model
            model = RandomForestModel(config, logger, **hyperparams)
            model.fit(X_train, y_train)
            
            # Evaluate
            y_pred = model.predict(X_test)
            evaluator = ModelEvaluator(['mae', 'rmse'])
            metrics = evaluator.evaluate(y_test, y_pred)
            
            # Save metrics
            model_repo.save_metrics(model_run_id, metrics, 'test')
            model_repo.update_model_run_status(model_run_id, 'completed')
            
            results.append({
                'model_run_id': model_run_id,
                'hyperparams': hyperparams,
                'metrics': metrics
            })
        
        db_session.commit()
        
        # Verify we can compare models
        assert len(results) == 2
        
        # Both should have metrics
        for result in results:
            assert 'MAE' in result['metrics']
            assert 'RMSE' in result['metrics']


class TestErrorHandling:
    """Test error handling in pipeline."""
    
    def test_model_run_failure_recorded(self, model_repo, db_session):
        """Test that model failures are properly recorded."""
        model_run_id = model_repo.create_model_run(
            ticker="FAIL",
            model_type="RandomForest",
            start_date=date(2020, 1, 1),
            end_date=date(2020, 12, 31),
            config_hash=hashlib.sha256(b"fail").hexdigest()
        )
        
        # Simulate failure
        error_message = "Training failed due to insufficient data"
        model_repo.update_model_run_status(
            model_run_id,
            'failed',
            error_message=error_message
        )
        
        db_session.commit()
        
        # Verify failure recorded
        model_run = model_repo.get_model_run(model_run_id)
        assert model_run.status == 'failed'
        assert model_run.error_message == error_message

