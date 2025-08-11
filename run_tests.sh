#!/bin/bash

# Test runner script for Itinerizer test suite

set -e  # Exit on error

echo "================================================"
echo "Itinerizer Test Suite Runner"
echo "================================================"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Default values
COVERAGE_THRESHOLD=80
TEST_TYPE="all"
VERBOSE=false
PARALLEL=false

# Parse command line arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        --unit)
            TEST_TYPE="unit"
            shift
            ;;
        --e2e)
            TEST_TYPE="e2e"
            shift
            ;;
        --smoke)
            TEST_TYPE="smoke"
            shift
            ;;
        --verbose|-v)
            VERBOSE=true
            shift
            ;;
        --parallel|-p)
            PARALLEL=true
            shift
            ;;
        --coverage)
            COVERAGE_THRESHOLD="$2"
            shift 2
            ;;
        --help|-h)
            echo "Usage: $0 [options]"
            echo ""
            echo "Options:"
            echo "  --unit          Run only unit tests"
            echo "  --e2e           Run only end-to-end tests"
            echo "  --smoke         Run only smoke tests"
            echo "  --verbose, -v   Verbose output"
            echo "  --parallel, -p  Run tests in parallel"
            echo "  --coverage N    Set coverage threshold (default: 80)"
            echo "  --help, -h      Show this help message"
            exit 0
            ;;
        *)
            echo -e "${RED}Unknown option: $1${NC}"
            exit 1
            ;;
    esac
done

# Install dependencies if needed
echo -e "${YELLOW}Checking dependencies...${NC}"
if ! python -c "import pytest" 2>/dev/null; then
    echo "Installing test dependencies..."
    pip install -r tests/requirements.txt
fi

# Build pytest command
PYTEST_CMD="python -m pytest"

if [ "$VERBOSE" = true ]; then
    PYTEST_CMD="$PYTEST_CMD -vv"
fi

if [ "$PARALLEL" = true ]; then
    PYTEST_CMD="$PYTEST_CMD -n auto"
fi

# Add test selection
case $TEST_TYPE in
    unit)
        echo -e "${GREEN}Running unit tests...${NC}"
        PYTEST_CMD="$PYTEST_CMD tests/unit/"
        ;;
    e2e)
        echo -e "${GREEN}Running end-to-end tests...${NC}"
        PYTEST_CMD="$PYTEST_CMD tests/e2e/"
        ;;
    smoke)
        echo -e "${GREEN}Running smoke tests...${NC}"
        PYTEST_CMD="$PYTEST_CMD -m smoke"
        ;;
    all)
        echo -e "${GREEN}Running all tests...${NC}"
        PYTEST_CMD="$PYTEST_CMD tests/"
        ;;
esac

# Add coverage options
PYTEST_CMD="$PYTEST_CMD --cov=sample-code --cov-report=term-missing --cov-report=html --cov-fail-under=$COVERAGE_THRESHOLD"

# Run tests
echo "================================================"
echo "Executing: $PYTEST_CMD"
echo "================================================"

if $PYTEST_CMD; then
    echo ""
    echo -e "${GREEN}✓ All tests passed!${NC}"
    echo ""
    echo "Coverage report available at: htmlcov/index.html"
    
    # Show summary statistics
    echo ""
    echo "Test Summary:"
    echo "-------------"
    pytest --co -q tests/ 2>/dev/null | tail -5
    
    exit 0
else
    echo ""
    echo -e "${RED}✗ Tests failed!${NC}"
    exit 1
fi