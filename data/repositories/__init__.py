"""Data repository pattern for database access."""
from data.repositories.base_repository import BaseRepository
from data.repositories.stock_repository import StockRepository
from data.repositories.macro_repository import MacroRepository
from data.repositories.model_repository import ModelRepository

__all__ = [
    'BaseRepository',
    'StockRepository',
    'MacroRepository',
    'ModelRepository',
]

