# features/transformers/feature_selection.py
import logging
import pandas as pd
import numpy as np
from sklearn.feature_selection import mutual_info_regression
from statsmodels.stats.outliers_influence import variance_inflation_factor
from features.transformers.base_transformer import BaseTransformer
from utils.vif_utils import calculate_vif_batch, hash_dataframe, save_vif_cache, load_vif_cache
from config import get_config

class FeatureSelectionTransformer(BaseTransformer):
    def __init__(self, **params):
        super().__init__(**params)
        self.correlation_threshold = self.params.get("correlation_threshold", 0.95)
        self.mi_threshold = self.params.get("mi_threshold", 0.01)
        self.vif_threshold = self.params.get("vif_threshold", 5.0)
        self.max_features = self.params.get("max_features", 50)
        self.iterative = self.params.get("apply_iterative_selection", True)
        self.essential_features = self.params.get("essential_features", [])
        self.target_col = self.params.get("target_col", "Close")
        self.max_iterations = self.params.get("max_iterations", 3)
        
        # Initialize state attributes
        self.selected_features_ = None
        self._is_fitted = False

    def fit(self, df: pd.DataFrame, y=None):
        """
        Fit the feature selector on training data.
        
        This method computes which features to keep based on correlation,
        mutual information, and VIF analysis. The selected features are
        stored and used in transform().
        
        Parameters
        ----------
        df : pd.DataFrame
            Training data with features and target column
        y : array-like, optional
            Target values (not used, target_col is used from df)
        
        Returns
        -------
        self
        """
        self.logger.debug(
            f"Starting FeatureSelectionTransformer fit. "
            f"Input shape={df.shape}, columns={list(df.columns)}"
        )
        
        # Run selection on training data to determine which features to keep
        df_selected = self.run_selection(df.copy())
        
        # Store the selected feature names (including target)
        self.selected_features_ = df_selected.columns.tolist()
        self._is_fitted = True
        
        self.logger.info(
            f"Feature selection fit complete. Selected {len(self.selected_features_)} "
            f"features from {df.shape[1]}: {self.selected_features_}"
        )
        
        return self

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Transform data by keeping only selected features.
        
        This method only drops columns that were not selected during fit().
        It does NOT recompute feature importance metrics, preventing data leakage.
        
        Parameters
        ----------
        df : pd.DataFrame
            Data to transform
        
        Returns
        -------
        pd.DataFrame
            Transformed data with only selected features
        """
        # Check if fitted
        if not self._is_fitted:
            raise ValueError(
                "FeatureSelectionTransformer must be fitted before transform(). "
                "Call fit() or fit_transform() first."
            )
        
        self.logger.debug(
            f"Starting FeatureSelectionTransformer transform. "
            f"Input shape={df.shape}, will select {len(self.selected_features_)} features"
        )
        
        # Only keep columns that were selected during fit
        # Handle case where some columns might be missing in test data
        available_features = [col for col in self.selected_features_ if col in df.columns]
        
        if len(available_features) < len(self.selected_features_):
            missing = set(self.selected_features_) - set(available_features)
            self.logger.warning(
                f"Some selected features are missing in transform data: {missing}"
            )
        
        df_transformed = df[available_features].copy()
        
        self.logger.debug(
            f"Finished FeatureSelectionTransformer transform. "
            f"Output shape={df_transformed.shape}"
        )
        
        return df_transformed

    def run_selection(self, df: pd.DataFrame):
        """
        Run feature selection logic (used during fit only).
        
        This method should only be called during fit(), never during transform().
        """
        iteration = 0
        prev_num_features = df.shape[1]
        
        while True:
            iteration += 1
            self.logger.debug(f"Feature selection iteration {iteration} start. Features: {df.shape[1]}")
            
            df = self.remove_high_correlation(df)
            df = self.mutual_info_filter(df)
            df = self.vif_filter(df)
            
            if df.shape[1] > self.max_features:
                df = self.limit_features(df)
            
            new_num_features = df.shape[1]
            self.logger.debug(f"After iteration {iteration}, features: {new_num_features}")
            
            if not self.iterative:
                break
            
            if new_num_features == prev_num_features or iteration >= self.max_iterations:
                self.logger.debug("No further change or max iterations reached.")
                break
            
            prev_num_features = new_num_features
        
        return df

    def remove_high_correlation(self, df: pd.DataFrame):
        self.logger.debug("Applying correlation filtering...")
        feat_cols = [c for c in df.columns if c != self.target_col]
        
        if len(feat_cols) < 2:
            self.logger.debug("Not enough features for correlation filtering.")
            return df
        
        corr_matrix = df[feat_cols].corr().abs()
        upper = corr_matrix.where(np.triu(np.ones(corr_matrix.shape), k=1).astype(bool))
        
        to_drop = set()
        for col in upper.columns:
            for row in upper.index:
                if upper.loc[row, col] > self.correlation_threshold:
                    candidates = [row, col]
                    if all(feat not in self.essential_features for feat in candidates):
                        variances = df[list(candidates)].var()
                        to_remove = variances.idxmin()
                        to_drop.add(to_remove)
                    else:
                        non_essential = [f for f in candidates if f not in self.essential_features]
                        if non_essential:
                            to_drop.add(non_essential[0])
        
        if to_drop:
            self.logger.info(f"Dropping {len(to_drop)} features due to high correlation: {to_drop}")
            df = df.drop(columns=list(to_drop), errors='ignore')
        
        return df

    def mutual_info_filter(self, df: pd.DataFrame):
        self.logger.debug("Applying mutual information filtering...")
        feat_cols = [c for c in df.columns if c != self.target_col]
        
        if not feat_cols:
            self.logger.debug("No features to apply MI on.")
            return df
        
        numeric_cols = df[feat_cols].select_dtypes(include=[np.number]).columns.tolist()
        
        if not numeric_cols:
            self.logger.debug("No numeric features for MI calculation.")
            return df
        
        y = df[self.target_col].values
        X = df[numeric_cols].values
        
        # Handle case where we have too few samples
        if len(y) < 5:
            self.logger.warning(
                f"Too few samples ({len(y)}) for mutual information calculation. Skipping MI filter."
            )
            return df
        
        try:
            mi = mutual_info_regression(X, y, random_state=42)
        except ValueError as e:
            self.logger.warning(f"Mutual information calculation failed: {e}. Skipping MI filter.")
            return df
        
        mi_results = pd.DataFrame({'Feature': numeric_cols, 'MI_Score': mi}).sort_values(by='MI_Score', ascending=False)
        
        keep = set(mi_results.loc[mi_results['MI_Score']>=self.mi_threshold, 'Feature'])
        keep = keep.union(self.essential_features)
        
        to_drop = set(numeric_cols) - keep
        
        if to_drop:
            self.logger.info(f"Dropping {len(to_drop)} features due to MI < {self.mi_threshold}: {to_drop}")
            df = df.drop(columns=list(to_drop), errors='ignore')
        
        return df

    def vif_filter(self, df: pd.DataFrame):
        self.logger.debug("Applying VIF filtering...")
        feat_cols = [c for c in df.columns if c != self.target_col]
        
        if len(feat_cols) < 2:
            self.logger.debug("Not enough features for VIF calculation.")
            return df
        
        numeric_cols = df[feat_cols].select_dtypes(include=[np.number]).columns.tolist()
        
        if len(numeric_cols) < 2:
            self.logger.debug("Not enough numeric features for VIF.")
            return df
        
        df_num = df[numeric_cols].replace([np.inf, -np.inf], np.nan).dropna()
        
        if df_num.shape[0] < 2:
            self.logger.debug("Not enough rows after cleaning for VIF calculation.")
            return df
        
        # Check caching options
        config = get_config()
        enable_vif_caching = config["app"].get("ENABLE_VIF_CACHING", True)
        vif_cache_path = config["app"].get("VIF_CACHE_PATH", "vif_cache.pkl")
        
        # Generate hash signature for current data
        signature = hash_dataframe(df_num)
        
        # Load cache if enabled
        vif_cache = {}
        if enable_vif_caching:
            vif_cache = load_vif_cache(vif_cache_path)
        
        # Check if we have cached results for this signature
        if enable_vif_caching and signature in vif_cache:
            self.logger.info(f"Using cached VIF results for signature {signature}.")
            filtered_features_list, vif_data = vif_cache[signature]
            
            dropped_feats = set(df_num.columns) - set(filtered_features_list)
            if dropped_feats:
                self.logger.info(f"Dropping {len(dropped_feats)} features due to cached high VIF: {dropped_feats}")
                df = df.drop(columns=list(dropped_feats), errors='ignore')
        else:
            # Compute VIF using batch method for better performance
            filtered_features, vif_data = calculate_vif_batch(
                features=df_num,
                essential_features=self.essential_features,
                vif_threshold=self.vif_threshold,
                batch_mode=True,
                debug=self.logger.isEnabledFor(logging.DEBUG),
                logger=self.logger
            )
            
            dropped_feats = set(df_num.columns) - set(filtered_features.columns)
            
            if dropped_feats:
                self.logger.info(f"Dropped {len(dropped_feats)} features due to high VIF: {dropped_feats}")
                df = df.drop(columns=list(dropped_feats), errors='ignore')
            
            # Store in cache if enabled
            if enable_vif_caching:
                vif_cache[signature] = (list(filtered_features.columns), vif_data)
                save_vif_cache(vif_cache_path, vif_cache)
        
        return df

    def limit_features(self, df: pd.DataFrame):
        self.logger.debug("Limiting number of features...")
        feat_cols = [c for c in df.columns if c != self.target_col]
        
        if not feat_cols:
            return df
        
        numeric_cols = df[feat_cols].select_dtypes(include=[np.number]).columns.tolist()
        
        if numeric_cols:
            variances = df[numeric_cols].var()
            essential_set = set(self.essential_features)
            top_features = variances.sort_values(ascending=False).index.tolist()
            
            final_list = []
            for f in top_features:
                if f in essential_set and f not in final_list:
                    final_list.append(f)
            
            for f in top_features:
                if f not in final_list:
                    final_list.append(f)
                if len(final_list) >= self.max_features:
                    break
            
            keep = set(final_list).union({self.target_col})
            drop = set(df.columns) - keep
            
            if drop:
                self.logger.info(f"Reducing feature set to top {self.max_features} features by variance.")
                df = df.drop(columns=list(drop), errors='ignore')
        else:
            keep = self.essential_features + [self.target_col]
            others = [c for c in df.columns if c not in keep]
            others = others[:(self.max_features - len(keep))]
            final_keep = set(keep).union(set(others))
            drop = set(df.columns) - final_keep
            
            if drop:
                self.logger.info(f"Reducing feature set to top {self.max_features} features arbitrarily.")
                df = df.drop(columns=list(drop), errors='ignore')
        
        return df

    def iterative_selection(self, df: pd.DataFrame):
        # Example: we've already done iterative logic in run_selection main loop.
        # This method could implement a more sophisticated iterative selection:
        # For now, we rely on run_selection's loop. If we want a separate method:
        # We could do repeated passes of MI/VIF/corr.
        return df

