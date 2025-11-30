"""SQLAlchemy ORM models for the database schema."""
from datetime import datetime
from typing import Optional

from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    DateTime,
    Date,
    ForeignKey,
    Index,
    UniqueConstraint,
    JSON,
    Text,
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()


class StockPrice(Base):
    """Stock price data table."""

    __tablename__ = "stock_prices"

    id = Column(Integer, primary_key=True, autoincrement=True)
    ticker = Column(String(10), nullable=False, index=True)
    date = Column(Date, nullable=False, index=True)
    open = Column(Float, nullable=True)
    high = Column(Float, nullable=True)
    low = Column(Float, nullable=True)
    close = Column(Float, nullable=False)
    volume = Column(Float, nullable=True)
    adjusted_close = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    __table_args__ = (
        UniqueConstraint("ticker", "date", name="uq_stock_ticker_date"),
        Index("idx_stock_ticker_date", "ticker", "date"),
    )

    def __repr__(self):
        return f"<StockPrice(ticker={self.ticker}, date={self.date}, close={self.close})>"


class MacroIndicator(Base):
    """Macroeconomic indicator data table (e.g., FRED data)."""

    __tablename__ = "macro_indicators"

    id = Column(Integer, primary_key=True, autoincrement=True)
    series_id = Column(String(50), nullable=False, index=True)
    date = Column(Date, nullable=False, index=True)
    value = Column(Float, nullable=False)
    series_name = Column(String(200), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    __table_args__ = (
        UniqueConstraint("series_id", "date", name="uq_macro_series_date"),
        Index("idx_macro_series_date", "series_id", "date"),
    )

    def __repr__(self):
        return f"<MacroIndicator(series_id={self.series_id}, date={self.date}, value={self.value})>"


class Commodity(Base):
    """Commodity price data table."""

    __tablename__ = "commodities"

    id = Column(Integer, primary_key=True, autoincrement=True)
    commodity_name = Column(String(50), nullable=False, index=True)
    date = Column(Date, nullable=False, index=True)
    price = Column(Float, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    __table_args__ = (
        UniqueConstraint("commodity_name", "date", name="uq_commodity_name_date"),
        Index("idx_commodity_name_date", "commodity_name", "date"),
    )

    def __repr__(self):
        return f"<Commodity(commodity_name={self.commodity_name}, date={self.date}, price={self.price})>"


class ModelRun(Base):
    """Model training run metadata table."""

    __tablename__ = "model_runs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    ticker = Column(String(10), nullable=False, index=True)
    model_type = Column(String(50), nullable=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    config_hash = Column(String(64), nullable=False)  # SHA-256 hash of config
    hyperparameters = Column(JSON, nullable=True)
    feature_names = Column(JSON, nullable=True)  # List of features used
    model_path = Column(String(500), nullable=True)  # Path to saved model file
    status = Column(
        String(20), nullable=False, default="pending"
    )  # pending, training, completed, failed
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    completed_at = Column(DateTime, nullable=True)

    # Relationships
    predictions = relationship(
        "Prediction", back_populates="model_run", cascade="all, delete-orphan"
    )
    metrics = relationship(
        "Metric", back_populates="model_run", cascade="all, delete-orphan"
    )

    __table_args__ = (Index("idx_model_ticker_created", "ticker", "created_at"),)

    def __repr__(self):
        return f"<ModelRun(id={self.id}, ticker={self.ticker}, model_type={self.model_type}, status={self.status})>"


class Prediction(Base):
    """Model prediction results table."""

    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    model_run_id = Column(
        Integer, ForeignKey("model_runs.id", ondelete="CASCADE"), nullable=False, index=True
    )
    date = Column(Date, nullable=False, index=True)
    predicted_value = Column(Float, nullable=False)
    actual_value = Column(Float, nullable=True)  # May be null for future predictions
    lower_bound = Column(Float, nullable=True)  # Confidence interval lower bound
    upper_bound = Column(Float, nullable=True)  # Confidence interval upper bound
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    model_run = relationship("ModelRun", back_populates="predictions")

    __table_args__ = (
        UniqueConstraint("model_run_id", "date", name="uq_prediction_run_date"),
        Index("idx_prediction_run_date", "model_run_id", "date"),
    )

    def __repr__(self):
        return f"<Prediction(model_run_id={self.model_run_id}, date={self.date}, predicted={self.predicted_value})>"


class Metric(Base):
    """Model evaluation metrics table."""

    __tablename__ = "metrics"

    id = Column(Integer, primary_key=True, autoincrement=True)
    model_run_id = Column(
        Integer, ForeignKey("model_runs.id", ondelete="CASCADE"), nullable=False, index=True
    )
    metric_name = Column(String(50), nullable=False)
    metric_value = Column(Float, nullable=False)
    dataset_type = Column(
        String(20), nullable=False
    )  # 'train', 'validation', 'test'
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    model_run = relationship("ModelRun", back_populates="metrics")

    __table_args__ = (
        UniqueConstraint(
            "model_run_id",
            "metric_name",
            "dataset_type",
            name="uq_metric_run_name_dataset",
        ),
        Index("idx_metric_run_name", "model_run_id", "metric_name"),
    )

    def __repr__(self):
        return f"<Metric(model_run_id={self.model_run_id}, metric_name={self.metric_name}, value={self.metric_value})>"

