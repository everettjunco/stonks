# Quick Start Guide

## 🚀 Get Started in 3 Steps

### 1. Install Dependencies
```bash
cd /home/joe/dev/stonks
pip install -r requirements.txt
```

### 2. Run the Web Interface
```bash
uvicorn server:app --reload --host 0.0.0.0 --port 8000
```

Then open: http://localhost:8000

### 3. Or Run Pipeline Programmatically
```python
from config import get_config
from pipeline.pipeline_runner import PipelineOrchestrator

# Initialize
config = get_config()
orchestrator = PipelineOrchestrator(config)

# Run step by step
raw_df = orchestrator.load_data(ticker="AAPL", start_date="2010-01-01", end_date="2020-01-01")
preprocessed_df = orchestrator.run_preprocessing()
features_df = orchestrator.run_feature_engineering()
model = orchestrator.train_model()
results = orchestrator.evaluate_model()

print(f"Results saved to: {results['predictions_path']}")
```

---

## 📊 Web Interface Workflow

1. **Select Data** → Choose ticker (AAPL, XOM, etc.), model (LSTM, RF, ARIMA), dates
2. **Preprocessing** → Imputation, scaling, stationarity transformations
3. **Feature Engineering** → Technical indicators, lags, rolling stats, feature selection
4. **Train Model** → Cross-validation, hyperparameter tuning, final training
5. **Evaluate** → Metrics (MAE, MSE, RMSE, MAPE) and predictions
6. **Visualize** → Interactive charts comparing actual vs predicted

---

## 🔧 Configuration

All settings in JSON files under `config/`:

- **app_config.json** - Main settings (model params, pipeline steps)
- **models_config.json** - Model definitions and hyperparameters
- **data_sources_config.json** - Stock tickers, commodities, macro indicators
- **caching_config.json** - Data caching settings
- **indicators_config.json** - Technical indicator configurations

---

## 📁 Project Structure

```
stonks/
├── modeling/           # ML models (LSTM, RF, ARIMA)
├── data/              # Data fetching & preprocessing
├── features/          # Feature engineering
├── pipeline/          # Pipeline orchestration
├── config/            # JSON configurations
├── templates/         # HTML templates
├── server.py          # FastAPI web server
└── results/           # Output (predictions, summaries)
```

---

## 🎯 Example: Quick LSTM Stock Prediction

```python
from pipeline.pipeline_runner import PipelineOrchestrator
from config import get_config

config = get_config()
orch = PipelineOrchestrator(config)

# Override config
orch.config["app"]["TICKER"] = "MSFT"
orch.config["user_overrides"] = {"selected_model": "lstm"}

# Execute
orch.load_data()
orch.run_preprocessing()
orch.run_feature_engineering()
orch.train_model()
orch.evaluate_model()

# Results in: ./results/predictions.csv
```

---

## ⚠️ Common Issues

**1. Redis not running (for Celery)**
```bash
# Start Redis
redis-server
```

**2. TensorFlow GPU issues**
```bash
# CPU-only install
pip install tensorflow-cpu
```

**3. Data fetch errors**
- Check internet connection
- Some FRED series require API key (set env var `FRED_API_KEY`)

---

## 📈 Available Models

| Model | Type | Best For | Speed |
|-------|------|----------|-------|
| **LSTM** | Deep Learning | Complex patterns, sequences | Slow |
| **Random Forest** | Ensemble | Non-linear, feature importance | Fast |
| **ARIMA** | Statistical | Time series, trend analysis | Medium |

---

## 🔍 Pipeline Steps Explained

### Preprocessing
1. **Imputation** - Fill missing values (ffill/bfill/mean)
2. **Downcast** - Reduce memory (float64→float32)
3. **Stationarity** - Differencing for ARIMA
4. **Scaling** - MinMax or Standard scaling

### Feature Engineering
1. **Indicators** - RSI, MACD, SMA technical indicators
2. **Lags** - Time-shifted features
3. **Rolling** - Moving averages and standard deviations
4. **Polynomial** - Interaction terms
5. **Backtesting** - Filter indicators by performance
6. **Selection** - Correlation, MI, VIF-based filtering

### Model Training
1. **Feature Subset Optimization** - Find best feature combinations
2. **Cross-Validation** - Time series CV with 5 folds
3. **Final Training** - Train on full dataset
4. **Evaluation** - MAE, MSE, RMSE, MAPE metrics

---

## 🎨 Customization

Edit `config/app_config.json` to change:
- Pipeline steps and their order
- Feature engineering parameters
- Model hyperparameters
- Data sources and date ranges

Example - Add Bollinger Bands indicator:
```json
{
  "name": "AddIndicatorsTransformer",
  "params": {
    "indicators_config": [
      {"name": "RSI", "params": {"time_window": 14}},
      {"name": "MACD", "params": {"span_short": 12, "span_long": 26}},
      {"name": "BB", "params": {"window": 20, "num_std": 2}}
    ]
  }
}
```
(Note: You'll need to create the BB indicator class)

---

## 📞 Support

Check `BUGFIXES.md` for known issues and fixes applied.

