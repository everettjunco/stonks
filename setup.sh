#!/bin/bash
# Setup script for stonks development environment

set -e

echo "=== Stonks Development Environment Setup ==="
echo ""

# Check Python version
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo "✓ Python version: $PYTHON_VERSION"

# Remove old virtual environment if exists
if [ -d "stonks" ]; then
    echo "⚠ Removing old virtual environment 'stonks/'"
    rm -rf stonks/
fi

# Create new virtual environment
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "Installing dependencies from requirements.txt..."
pip install -r requirements.txt

# Install pre-commit hooks
echo "Installing pre-commit hooks..."
pre-commit install

# Create necessary directories
echo "Creating necessary directories..."
mkdir -p results/data_cache
mkdir -p results/model_cache
mkdir -p logs
mkdir -p models

# Create .env file from template if it doesn't exist
if [ ! -f ".env" ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "⚠ Please edit .env file with your configuration"
fi

echo ""
echo "=== Setup Complete! ==="
echo ""
echo "To activate the virtual environment, run:"
echo "  source venv/bin/activate"
echo ""
echo "To run tests:"
echo "  pytest tests/unit -v"
echo ""
echo "To run the application:"
echo "  uvicorn server:app --reload"
echo ""

