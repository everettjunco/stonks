# features/transformers/backtesting.py
import pandas as pd
from features.transformers.base_transformer import BaseTransformer
from modeling.backtester import Backtester

class BacktestingTransformer(BaseTransformer):
    def __init__(self, **params):
        super().__init__(**params)
        self.signal_type = self.params.get("signal_type", "indicator")
        self.thresholds_config = self.params.get("thresholds_config", {})
        self.selection_criteria = self.params.get("selection_criteria", "max_win_rate")
        self.top_n = self.params.get("top_n", 5)

    def fit(self, df: pd.DataFrame, y=None):
        return self

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        self.logger.debug(
            f"Starting BacktestingTransformer transform. "
            f"Input shape={df.shape}, columns={list(df.columns)}"
        )
        
        if "Close" not in df.columns:
            self.logger.warning("Backtesting requires 'Close' column. Skipping.")
            return df
        
        results = []
        backtester = Backtester()
        
        for indicator_name, th in self.thresholds_config.items():
            if indicator_name not in df.columns:
                self.logger.warning(f"Indicator '{indicator_name}' not found. Skipping.")
                continue
            
            self.logger.debug(
                f"Backtesting indicator '{indicator_name}' with thresholds={th}"
            )
            cumulative_returns, win_rate = backtester.backtest_strategy(
                data=df,
                signal_column=indicator_name,
                signal_type=self.signal_type,
                thresholds=th
            )
            
            if cumulative_returns is None:
                self.logger.debug(f"No valid trades for '{indicator_name}', skipping.")
                continue
            
            self.logger.debug(
                f"Indicator '{indicator_name}' win_rate={win_rate}"
            )
            results.append((indicator_name, win_rate))
        
        if results:
            results.sort(key=lambda x: x[1], reverse=True)
            selected = [r[0] for r in results[:self.top_n]]
            all_indicators = [col for col in df.columns if col in self.thresholds_config.keys()]
            to_drop = set(all_indicators) - set(selected)
            
            if to_drop:
                self.logger.info(f"Dropping low-performance indicators: {to_drop}")
                df.drop(columns=list(to_drop), inplace=True, errors='ignore')
        
        self.logger.debug(
            f"Finished BacktestingTransformer transform. "
            f"Output shape={df.shape}, columns={list(df.columns)}"
        )
        return df

