# Preprocessing Pipeline Usage Guide

## Avoiding Data Leakage

### ✅ CORRECT Usage Pattern

When working with train/test splits, always fit preprocessing on training data only:

```python
from data.preprocessing.preprocessing_pipeline import PreprocessingPipeline

# 1. Split your data first
train_data = full_data.iloc[:split_idx]
test_data = full_data.iloc[split_idx:]

# 2. Configure preprocessing
preprocessing_config = [
    {"name": "ImputationTransformer", "params": {"strategy": "mean"}},
    {"name": "ScalingTransformer", "params": {"scaler_type": "Standard", "exclude": ["target"]}}
]

# 3. Create pipeline
pipeline = PreprocessingPipeline(preprocessing_config)

# 4. Fit on TRAINING data ONLY
pipeline.fit(train_data)

# 5. Transform both train and test using the fitted pipeline
train_preprocessed = pipeline.transform(train_data)
test_preprocessed = pipeline.transform(test_data)
```

### ❌ INCORRECT Usage (Data Leakage!)

**DO NOT** use `fit_transform()` on the full dataset before splitting:

```python
# WRONG - This leaks test data into preprocessing statistics!
full_preprocessed = pipeline.fit_transform(full_data)
train = full_preprocessed[:split_idx]  # Already contaminated!
test = full_preprocessed[split_idx:]   # Already contaminated!
```

## Why This Matters

When you fit preprocessing transformers (scalers, imputers) on the full dataset:

1. **Scaler** learns mean/std/min/max from test data → model sees future information
2. **Imputer** learns mean/median from test data → model sees future statistics
3. **Feature selection** might select features that only work on test data

This leads to **overly optimistic performance estimates** that won't generalize to production.

## Time Series Special Considerations

For time series data:
- Always split **chronologically** (oldest → newest)
- Fit preprocessing on past data only
- Transform future data using past statistics
- This mimics real-world deployment where you only have historical data

## Tests

See `tests/integration/test_preprocessing_no_leakage.py` for comprehensive examples of correct usage patterns.

