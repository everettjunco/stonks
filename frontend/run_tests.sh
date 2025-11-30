#!/bin/bash
# Frontend test runner script

set -e

echo "=== Stonks Frontend Test Suite ==="
echo ""

# Change to frontend directory
cd "$(dirname "$0")"

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if pytest is installed
if ! command -v pytest &> /dev/null; then
    echo -e "${RED}pytest not found. Installing dependencies...${NC}"
    pip install -r requirements.txt
fi

echo -e "${YELLOW}Running frontend tests...${NC}"
echo ""

# Run tests based on argument
case "${1:-all}" in
    unit)
        echo "Running unit tests only..."
        pytest -m unit -v
        ;;
    integration)
        echo "Running integration tests only..."
        pytest -m integration -v
        ;;
    coverage)
        echo "Running tests with coverage..."
        pytest --cov=frontend --cov-report=term-missing --cov-report=html
        echo ""
        echo -e "${GREEN}Coverage report generated in htmlcov/index.html${NC}"
        ;;
    quick)
        echo "Running quick tests (excluding slow)..."
        pytest -m "not slow" -v
        ;;
    *)
        echo "Running all tests..."
        pytest -v
        ;;
esac

EXIT_CODE=$?

if [ $EXIT_CODE -eq 0 ]; then
    echo ""
    echo -e "${GREEN}✓ All tests passed!${NC}"
else
    echo ""
    echo -e "${RED}✗ Some tests failed${NC}"
fi

exit $EXIT_CODE

