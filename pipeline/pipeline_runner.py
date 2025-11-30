# pipeline/pipeline_runner.py
import logging
import os
import json
import pandas as pd
from datetime import datetime
import sys
import traceback
from config import get_config
from data.data_manager import DataManager
from data.preprocessing.preprocessing_pipeline import PreprocessingPipeline
from data.splitting import TimeSeriesSplitter
from features.feature_pipeline import FeaturePipeline
from modeling.models import MODEL_REGISTRY
from modeling.model_registry import get_model_class
from modeling.pipeline.model_pipeline import ModelPipeline

logger = logging.getLogger(__name__)

class PipelineOrchestrator:
    """
    The PipelineOrchestrator class runs each step of the pipeline on-demand and stores 
    intermediate results.
    
    This allows a front-end to trigger steps incrementally and visualize intermediate states.
    """
    
    def __init__(self, config=None):
        self.config = config if config else get_config()
        self.state = {}
        self.logger = logging.getLogger(self.__class__.__name__)

    def load_data(self, ticker=None, start_date=None, end_date=None):
        """
        Load raw data from data sources (stock, commodities, macro), run basic validation, 
        and cache result in self.state.
        """
        self.logger.info("Loading raw data...")
        data_manager = DataManager(self.config)
        raw_df = data_manager.load_raw_data(ticker=ticker, start_date=start_date, end_date=end_date)
        
        self.state["raw_df"] = raw_df
        self.logger.info(f"Raw data loaded with shape: {raw_df.shape}")
        return raw_df
    
    def split_data(self, train_ratio=0.7, val_ratio=0.15, test_ratio=0.15, gap=0):
        """
        Split raw data into train, validation, and test sets using time-aware splitting.
        
        This should be called AFTER load_data() and BEFORE run_preprocessing() to prevent
        data leakage.
        
        Parameters
        ----------
        train_ratio : float
            Proportion of data for training (default 0.7)
        val_ratio : float
            Proportion of data for validation (default 0.15)
        test_ratio : float
            Proportion of data for testing (default 0.15)
        gap : int
            Number of samples to skip between sets (default 0)
        """
        if "raw_df" not in self.state:
            raise ValueError("No raw data found in state. Call load_data() first.")
        
        raw_df = self.state["raw_df"]
        
        self.logger.info(
            f"Splitting data with ratios: train={train_ratio}, val={val_ratio}, "
            f"test={test_ratio}, gap={gap}"
        )
        
        splitter = TimeSeriesSplitter(
            train_ratio=train_ratio,
            val_ratio=val_ratio,
            test_ratio=test_ratio,
            gap=gap
        )
        
        train_df, val_df, test_df = splitter.split(raw_df)
        
        self.state["train_df"] = train_df
        self.state["val_df"] = val_df
        self.state["test_df"] = test_df
        
        self.logger.info(
            f"Data split completed: train={train_df.shape}, val={val_df.shape}, "
            f"test={test_df.shape}"
        )
        
        return train_df, val_df, test_df

    def run_preprocessing(self, fit_on_train_only=False):
        """
        Run preprocessing steps (imputation, downcasting, stationarity, scaling, etc.).
        Uses the pipeline defined in config under 'preprocessing_pipeline_steps'.
        
        Parameters
        ----------
        fit_on_train_only : bool
            If True, fits preprocessing only on training split (prevents data leakage).
            If False, fits on all data (old behavior, not recommended for time series).
        """
        if "raw_df" not in self.state:
            raise ValueError("No raw data found in state. Call load_data() first.")
        
        raw_df = self.state["raw_df"]
        
        preprocessing_steps = self.config["app"].get("preprocessing_pipeline_steps", [])
        
        if not preprocessing_steps:
            self.logger.info("No preprocessing steps defined. Using raw data as preprocessed_df.")
            preprocessed_df = raw_df
        else:
            self.logger.info("Running PreprocessingPipeline steps...")
            prep_pipeline = PreprocessingPipeline(preprocessing_steps)
            
            if fit_on_train_only and "train_df" in self.state:
                # Fit on training data only (prevents data leakage)
                self.logger.info("Fitting preprocessing on training data only (no data leakage)")
                prep_pipeline.fit(self.state["train_df"])
                
                # Transform all splits
                if "train_df" in self.state:
                    self.state["train_preprocessed"] = prep_pipeline.transform(self.state["train_df"])
                if "val_df" in self.state:
                    self.state["val_preprocessed"] = prep_pipeline.transform(self.state["val_df"])
                if "test_df" in self.state:
                    self.state["test_preprocessed"] = prep_pipeline.transform(self.state["test_df"])
                
                # For backward compatibility, also set preprocessed_df
                preprocessed_df = self.state["train_preprocessed"]
                self.logger.info(
                    f"Preprocessing completed on splits: "
                    f"train={self.state['train_preprocessed'].shape}, "
                    f"val={self.state.get('val_preprocessed', pd.DataFrame()).shape}, "
                    f"test={self.state.get('test_preprocessed', pd.DataFrame()).shape}"
                )
            else:
                # Old behavior: fit_transform on all data (data leakage risk!)
                if fit_on_train_only:
                    self.logger.warning(
                        "fit_on_train_only=True but no train split found. "
                        "Call split_data() first to enable proper train/test splitting."
                    )
                preprocessed_df = prep_pipeline.fit_transform(raw_df)
                self.logger.info(f"Preprocessing completed. Shape: {preprocessed_df.shape}")
            
            # Store the pipeline for later use
            self.state["preprocessing_pipeline"] = prep_pipeline
        
        self.state["preprocessed_df"] = preprocessed_df
        return preprocessed_df

    def run_feature_engineering(self):
        """
        Run feature engineering steps (adding indicators, lags, rolling stats, 
        feature selection, etc.) defined in 'feature_pipeline_steps'.
        """
        if "preprocessed_df" not in self.state:
            raise ValueError("No preprocessed data found. Call run_preprocessing() first.")
        
        preprocessed_df = self.state["preprocessed_df"]
        
        feature_pipeline_steps = self.config["app"].get("feature_pipeline_steps", [])
        
        if not feature_pipeline_steps:
            self.logger.warning("No feature pipeline steps defined. Using preprocessed_df as final_features_df.")
            final_features_df = preprocessed_df
        else:
            self.logger.info("Running FeaturePipeline steps...")
            feat_pipeline = FeaturePipeline(feature_pipeline_steps)
            final_features_df = feat_pipeline.fit_transform(preprocessed_df)
            self.logger.info(f"Feature engineering completed. Final features shape: {final_features_df.shape}")
        
        self.state["final_features_df"] = final_features_df
        return final_features_df

    def train_model(self):
        """
        Train the selected model using the final features.
        
        If data was split using split_data(), uses the preprocessed train/val splits.
        Otherwise falls back to splitting the final_features_df.
        """
        target_col = self.config["app"].get("TARGET_COL", "Close")
        
        # Check if we have preprocessed splits (recommended approach)
        if "train_preprocessed" in self.state and "val_preprocessed" in self.state:
            # Use the properly split and preprocessed data
            train_features = self.state.get("train_features", self.state["train_preprocessed"])
            val_features = self.state.get("val_features", self.state["val_preprocessed"])
            
            if target_col not in train_features.columns:
                raise ValueError(f"Target column '{target_col}' not found in training features.")
            
            X_train = train_features.drop(columns=[target_col], errors='ignore').values
            y_train = train_features[target_col].values
            X_val = val_features.drop(columns=[target_col], errors='ignore').values
            y_val = val_features[target_col].values
            
            self.logger.info(
                f"Using preprocessed splits for training: "
                f"train={X_train.shape}, val={X_val.shape}"
            )
        elif "final_features_df" in self.state:
            # Fallback: use old approach (data leakage risk!)
            self.logger.warning(
                "Using final_features_df without proper splits. "
                "Consider calling split_data() before preprocessing to prevent data leakage."
            )
            final_features_df = self.state["final_features_df"]
            
            if target_col not in final_features_df.columns:
                raise ValueError(f"Target column '{target_col}' not found in final features.")
            
            X = final_features_df.drop(columns=[target_col], errors='ignore').values
            y = final_features_df[target_col].values
            
            # Split data for training/validation (chronologically)
            train_ratio = 0.8
            n = len(X)
            split_idx = int(n * train_ratio)
            X_train, y_train = X[:split_idx], y[:split_idx]
            X_val, y_val = X[split_idx:], y[split_idx:]
        else:
            raise ValueError(
                "No feature data found. Call run_feature_engineering() first, "
                "or use split_data() + run_preprocessing() for proper train/test splitting."
            )
        
        # Decide which model to use
        models_config = self.config["models"]
        user_overrides = self.config.get("user_overrides", {}) or {}
        user_model_choice = user_overrides.get("selected_model")
        model_type = user_model_choice if user_model_choice else models_config.get("DEFAULT_MODEL", "lstm")
        
        available_models = models_config.get("AVAILABLE_MODELS", [])
        model_entry = next((m for m in available_models if m["name"] == model_type), None)
        
        if model_entry is None:
            raise ValueError(f"Model type '{model_type}' not found in models_config.")
        
        model_class = get_model_class(model_type)
        hyperparams = model_entry.get("default_hyperparams", {})
        
        model = model_class(self.config, logger=self.logger, **hyperparams)
        
        model_pipeline_steps = self.config["app"].get("model_pipeline_steps", [])
        
        if not model_pipeline_steps:
            self.logger.warning("No model pipeline steps defined. Directly training the final model.")
            model.fit(X_train, y_train)
        else:
            self.logger.info("Running model pipeline steps...")
            model_pipeline = ModelPipeline(model_pipeline_steps)
            model = model_pipeline.run(model, X_train, y_train, X_val, y_val)
            self.logger.info("Model pipeline completed.")
        
        self.state["trained_model"] = model
        return model

    def evaluate_model(self):
        """
        Evaluate the trained model, generate predictions, and save results 
        (metrics, predictions, summary) for visualization.
        """
        if "trained_model" not in self.state:
            raise ValueError("No trained model found. Call train_model() first.")
        
        if "final_features_df" not in self.state:
            raise ValueError("No final features to predict. Call run_feature_engineering() first.")
        
        model = self.state["trained_model"]
        final_features_df = self.state["final_features_df"]
        
        target_col = self.config["app"].get("TARGET_COL", "Close")
        X = final_features_df.drop(columns=[target_col], errors='ignore').values
        y = final_features_df[target_col].values
        
        self.logger.info("Evaluating model...")
        y_pred = model.predict(X)
        
        final_df = final_features_df.copy()
        final_df["Predicted"] = y_pred
        
        # Save predictions
        predictions_path = self.config["app"].get("PREDICTIONS_PATH", "./results/predictions.csv")
        final_df.to_csv(predictions_path, index=True)
        self.logger.info(f"Predictions saved to {predictions_path}")
        
        # Save summary
        summary_path = self.config["app"].get("SUMMARY_PATH", "./results/summary.json")
        summary_data = {
            "Ticker": self.config["app"].get("TICKER", ""),
            "Model_Type": self.config["models"].get("DEFAULT_MODEL", "lstm"),
            "Start_Date": self.config["app"].get("START_DATE", ""),
            "End_Date": self.config["app"].get("END_DATE", ""),
            "Look_Back": self.config["app"].get("LOOK_BACK", 60),
            "Future_Steps": self.config["app"].get("FUTURE_STEPS", 1),
            "Features_Used": list(final_features_df.columns)
        }
        
        with open(summary_path, "w") as f:
            json.dump(summary_data, f, indent=4)
        
        self.logger.info(f"Summary saved to {summary_path}")
        
        # Store evaluation results in state if needed
        self.state["evaluation"] = {
            "predictions_path": predictions_path,
            "summary_path": summary_path
        }
        
        return self.state["evaluation"]


# If you need a convenience run (not strictly required now),
# you could still implement a simple method to run everything:
def run_full_pipeline():
    try:
        config = get_config()
        orchestrator = PipelineOrchestrator(config)
        
        orchestrator.load_data()
        orchestrator.run_preprocessing()
        orchestrator.run_feature_engineering()
        orchestrator.train_model()
        orchestrator.evaluate_model()
        
        logger.info("Pipeline completed successfully.")
    except Exception as e:
        logger.error("Pipeline failed with exception:")
        logger.error(traceback.format_exc())
        sys.exit(1)

