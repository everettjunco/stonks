# my_project/data/__init__.py
"""
The data package handles all aspects of data retrieval, processing, and preparation 
for the pipeline.

Enhancements included:
- Pandera-based schema checks in schema_checks.py.
- Flexible splitting logic based on config (fraction or TEST_START_DATE).
- Advanced caching with config hashing.
- Memory optimization by downcasting numeric types if enabled in config.
- Temporal consistency checks to ensure strictly increasing DateTimeIndex.
- Conditional application of transformations (scaling, differencing) based on 
  required_transformations parameter.
- Metadata tracking for caching to ensure reproducibility.

Modules:
- fetchers: Classes to fetch raw data from external sources (Yahoo Finance, FRED).
- merger.py: Merge multiple datasets into a single DataFrame.
- preprocessor.py: Preprocess data without leakage, handle missing values, transformations.
- data_manager.py: Orchestrates the entire data loading and preparation.
- cache_manager.py: Caching utilities with metadata and hashing.
- storage_utils.py: FS utilities (placeholder for DB integration).
- schema_checks.py: Pandera schemas for validation.

This robust setup ensures a reproducible and flexible data pipeline.
"""

