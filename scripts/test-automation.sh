#!/bin/bash

# Advanced test automation script for Itinerizer
# Provides enhanced testing capabilities beyond the basic run_tests.sh

set -e  # Exit on error

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
RESULTS_DIR="$PROJECT_ROOT/test-results"
REPORTS_DIR="$PROJECT_ROOT/test-reports"
COVERAGE_DIR="$PROJECT_ROOT/htmlcov"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
NC='\033[0m' # No Color

# Default configuration
PARALLEL_WORKERS=4
TIMEOUT_SECONDS=300
COVERAGE_THRESHOLD=80
GENERATE_REPORTS=true
SEND_NOTIFICATIONS=false
SLACK_WEBHOOK=""
DISCORD_WEBHOOK=""

# Function to print colored output
print_header() {
    echo ""
    echo "================================================"
    echo -e "${BLUE}$1${NC}"
    echo "================================================"
}

print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_debug() {
    if [ "$VERBOSE" = true ]; then
        echo -e "${PURPLE}[DEBUG]${NC} $1"
    fi
}

# Function to show usage
show_help() {
    cat << EOF
Advanced Test Automation Script for Itinerizer

Usage: $0 [options]

Options:
  --suite SUITE           Test suite to run (unit|e2e|integration|all|custom)
  --parallel WORKERS      Number of parallel workers (default: 4)
  --timeout SECONDS       Timeout per test in seconds (default: 300)
  --coverage THRESHOLD    Coverage threshold percentage (default: 80)
  --format FORMAT         Output format (junit|tap|json|html|all)
  --reports               Generate detailed HTML reports
  --no-reports            Skip report generation
  --notify                Send notifications on completion
  --slack-webhook URL     Slack webhook URL for notifications
  --discord-webhook URL   Discord webhook URL for notifications
  --docker                Run tests in Docker containers
  --clean                 Clean test artifacts before running
  --watch                 Run in watch mode (re-run on file changes)
  --profile               Enable performance profiling
  --memory-check          Enable memory leak detection
  --stress-test           Run stress tests
  --smoke-only            Run only smoke tests
  --verbose, -v           Verbose output
  --quiet, -q             Quiet output
  --dry-run               Show what would be done without executing
  --help, -h              Show this help

Test Suites:
  unit                    Run unit tests only
  e2e                     Run end-to-end tests only
  integration             Run integration tests only
  all                     Run all test types
  custom                  Run custom test selection (prompts for selection)

Examples:
  $0 --suite unit --parallel 8 --reports
  $0 --suite all --coverage 85 --notify --docker
  $0 --stress-test --timeout 600
  $0 --watch --suite unit
  $0 --custom --format html --profile

EOF
}

# Parse command line arguments
SUITE="all"
FORMAT="junit"
DOCKER_MODE=false
CLEAN_FIRST=false
WATCH_MODE=false
PROFILE_MODE=false
MEMORY_CHECK=false
STRESS_TEST=false
SMOKE_ONLY=false
VERBOSE=false
QUIET=false
DRY_RUN=false

while [[ $# -gt 0 ]]; do
    case $1 in
        --suite)
            SUITE="$2"
            shift 2
            ;;
        --parallel)
            PARALLEL_WORKERS="$2"
            shift 2
            ;;
        --timeout)
            TIMEOUT_SECONDS="$2"
            shift 2
            ;;
        --coverage)
            COVERAGE_THRESHOLD="$2"
            shift 2
            ;;
        --format)
            FORMAT="$2"
            shift 2
            ;;
        --reports)
            GENERATE_REPORTS=true
            shift
            ;;
        --no-reports)
            GENERATE_REPORTS=false
            shift
            ;;
        --notify)
            SEND_NOTIFICATIONS=true
            shift
            ;;
        --slack-webhook)
            SLACK_WEBHOOK="$2"
            SEND_NOTIFICATIONS=true
            shift 2
            ;;
        --discord-webhook)
            DISCORD_WEBHOOK="$2"
            SEND_NOTIFICATIONS=true
            shift 2
            ;;
        --docker)
            DOCKER_MODE=true
            shift
            ;;
        --clean)
            CLEAN_FIRST=true
            shift
            ;;
        --watch)
            WATCH_MODE=true
            shift
            ;;
        --profile)
            PROFILE_MODE=true
            shift
            ;;
        --memory-check)
            MEMORY_CHECK=true
            shift
            ;;
        --stress-test)
            STRESS_TEST=true
            shift
            ;;
        --smoke-only)
            SMOKE_ONLY=true
            shift
            ;;
        --verbose|-v)
            VERBOSE=true
            shift
            ;;
        --quiet|-q)
            QUIET=true
            shift
            ;;
        --dry-run)
            DRY_RUN=true
            shift
            ;;
        --help|-h)
            show_help
            exit 0
            ;;
        *)
            echo -e "${RED}Unknown option: $1${NC}"
            show_help
            exit 1
            ;;
    esac
done

# Setup directories
setup_directories() {
    print_debug "Setting up test directories..."
    mkdir -p "$RESULTS_DIR" "$REPORTS_DIR" "$COVERAGE_DIR"
    
    if [ "$CLEAN_FIRST" = true ]; then
        print_status "Cleaning previous test artifacts..."
        rm -rf "$RESULTS_DIR"/* "$REPORTS_DIR"/* "$COVERAGE_DIR"/*
    fi
}

# Environment validation
validate_environment() {
    print_debug "Validating test environment..."
    
    # Check Python
    if ! command -v python3 &> /dev/null; then
        print_error "Python 3 is required"
        exit 1
    fi
    
    # Check Docker if needed
    if [ "$DOCKER_MODE" = true ]; then
        if ! command -v docker &> /dev/null; then
            print_error "Docker is required for --docker mode"
            exit 1
        fi
        
        if ! command -v docker-compose &> /dev/null; then
            print_error "Docker Compose is required for --docker mode"
            exit 1
        fi
    fi
    
    # Check dependencies
    if [ "$DOCKER_MODE" = false ]; then
        if ! python3 -c "import pytest" 2>/dev/null; then
            print_warning "Installing test dependencies..."
            pip3 install -r tests/requirements.txt
        fi
    fi
}

# Custom test selection
custom_test_selection() {
    print_header "Custom Test Selection"
    
    echo "Available test categories:"
    echo "1. Unit Tests (tests/unit/)"
    echo "2. End-to-End Tests (tests/e2e/)"
    echo "3. Integration Tests (web UI integration)"
    echo "4. API Endpoint Tests"
    echo "5. Analytics Tests"
    echo "6. Validation Tests"
    echo "7. Performance Tests"
    echo "8. Security Tests"
    
    echo ""
    read -p "Select categories (comma-separated numbers): " selection
    
    PYTEST_ARGS=""
    IFS=',' read -ra SELECTED <<< "$selection"
    for i in "${SELECTED[@]}"; do
        case $i in
            1) PYTEST_ARGS="$PYTEST_ARGS tests/unit/" ;;
            2) PYTEST_ARGS="$PYTEST_ARGS tests/e2e/" ;;
            3) PYTEST_ARGS="$PYTEST_ARGS -k 'integration'" ;;
            4) PYTEST_ARGS="$PYTEST_ARGS -k 'endpoint'" ;;
            5) PYTEST_ARGS="$PYTEST_ARGS -k 'analytics'" ;;
            6) PYTEST_ARGS="$PYTEST_ARGS -k 'validation'" ;;
            7) PYTEST_ARGS="$PYTEST_ARGS -m 'benchmark'" ;;
            8) PYTEST_ARGS="$PYTEST_ARGS -m 'security'" ;;
        esac
    done
    
    echo "Selected test args: $PYTEST_ARGS"
}

# Build pytest command
build_pytest_command() {
    local cmd="python3 -m pytest"
    
    # Add test selection
    case $SUITE in
        unit)
            cmd="$cmd tests/unit/"
            ;;
        e2e)
            cmd="$cmd tests/e2e/"
            ;;
        integration)
            cmd="$cmd -k 'integration'"
            ;;
        custom)
            custom_test_selection
            cmd="$cmd $PYTEST_ARGS"
            ;;
        all)
            cmd="$cmd tests/"
            ;;
    esac
    
    # Add markers
    if [ "$SMOKE_ONLY" = true ]; then
        cmd="$cmd -m smoke"
    fi
    
    if [ "$STRESS_TEST" = true ]; then
        cmd="$cmd -m 'stress or benchmark'"
    fi
    
    # Add parallel execution
    if [ "$PARALLEL_WORKERS" -gt 1 ]; then
        cmd="$cmd -n $PARALLEL_WORKERS"
    fi
    
    # Add timeout
    cmd="$cmd --timeout=$TIMEOUT_SECONDS"
    
    # Add coverage
    cmd="$cmd --cov=sample-code --cov-report=term-missing --cov-report=html:$COVERAGE_DIR --cov-report=xml:coverage.xml --cov-fail-under=$COVERAGE_THRESHOLD"
    
    # Add output format
    case $FORMAT in
        junit)
            cmd="$cmd --junit-xml=$RESULTS_DIR/test-results.xml"
            ;;
        tap)
            cmd="$cmd --tap-stream --tap-files"
            ;;
        json)
            cmd="$cmd --json-report --json-report-file=$RESULTS_DIR/test-results.json"
            ;;
        html)
            cmd="$cmd --html=$REPORTS_DIR/test-report.html --self-contained-html"
            ;;
        all)
            cmd="$cmd --junit-xml=$RESULTS_DIR/test-results.xml --html=$REPORTS_DIR/test-report.html --self-contained-html --json-report --json-report-file=$RESULTS_DIR/test-results.json"
            ;;
    esac
    
    # Add verbosity
    if [ "$VERBOSE" = true ]; then
        cmd="$cmd -vv"
    elif [ "$QUIET" = true ]; then
        cmd="$cmd -q"
    else
        cmd="$cmd -v"
    fi
    
    # Add profiling
    if [ "$PROFILE_MODE" = true ]; then
        cmd="$cmd --profile-svg --profile"
    fi
    
    # Add memory checking
    if [ "$MEMORY_CHECK" = true ]; then
        cmd="$cmd --memprof"
    fi
    
    echo "$cmd"
}

# Run tests in Docker
run_docker_tests() {
    print_header "Running Tests in Docker"
    
    local compose_file="docker-compose.test.yml"
    
    if [ "$DRY_RUN" = true ]; then
        print_status "Would run: docker-compose -f $compose_file up --build --abort-on-container-exit"
        return 0
    fi
    
    case $SUITE in
        unit)
            docker-compose -f "$compose_file" up --build unit-tests
            ;;
        e2e)
            docker-compose -f "$compose_file" up --build e2e-tests
            ;;
        integration)
            docker-compose -f "$compose_file" up --build test-runner
            ;;
        all)
            docker-compose -f "$compose_file" up --build --abort-on-container-exit
            ;;
    esac
}

# Run tests locally
run_local_tests() {
    print_header "Running Tests Locally"
    
    local cmd=$(build_pytest_command)
    
    if [ "$DRY_RUN" = true ]; then
        print_status "Would run: $cmd"
        return 0
    fi
    
    print_status "Executing: $cmd"
    
    if [ "$WATCH_MODE" = true ]; then
        print_status "Starting watch mode (press Ctrl+C to stop)..."
        while true; do
            $cmd
            print_status "Watching for changes... (press Ctrl+C to stop)"
            sleep 2
        done
    else
        $cmd
    fi
}

# Generate reports
generate_reports() {
    if [ "$GENERATE_REPORTS" = false ]; then
        return 0
    fi
    
    print_header "Generating Test Reports"
    
    # Generate coverage badge
    if command -v coverage-badge &> /dev/null; then
        print_status "Generating coverage badge..."
        coverage-badge -o "$REPORTS_DIR/coverage-badge.svg"
    fi
    
    # Generate test summary
    print_status "Generating test summary..."
    python3 << EOF
import json
import xml.etree.ElementTree as ET
from pathlib import Path
import datetime

results_dir = Path("$RESULTS_DIR")
reports_dir = Path("$REPORTS_DIR")

summary = {
    "timestamp": datetime.datetime.now().isoformat(),
    "project": "Itinerizer",
    "suite": "$SUITE",
    "environment": "Docker" if $DOCKER_MODE else "Local",
    "results": {}
}

# Parse JUnit XML if available
junit_file = results_dir / "test-results.xml"
if junit_file.exists():
    try:
        tree = ET.parse(junit_file)
        root = tree.getroot()
        summary["results"]["junit"] = {
            "tests": int(root.get("tests", 0)),
            "failures": int(root.get("failures", 0)),
            "errors": int(root.get("errors", 0)),
            "skipped": int(root.get("skipped", 0)),
            "time": float(root.get("time", 0))
        }
    except Exception as e:
        print(f"Error parsing JUnit XML: {e}")

# Parse coverage XML if available
coverage_file = Path("coverage.xml")
if coverage_file.exists():
    try:
        tree = ET.parse(coverage_file)
        root = tree.getroot()
        coverage_rate = float(root.get("line-rate", 0)) * 100
        summary["coverage"] = {
            "line_rate": coverage_rate,
            "threshold": $COVERAGE_THRESHOLD,
            "passed": coverage_rate >= $COVERAGE_THRESHOLD
        }
    except Exception as e:
        print(f"Error parsing coverage XML: {e}")

# Save summary
with open(reports_dir / "test-summary.json", "w") as f:
    json.dump(summary, f, indent=2)

print("Test summary generated!")
print(json.dumps(summary, indent=2))
EOF
}

# Send notifications
send_notifications() {
    if [ "$SEND_NOTIFICATIONS" = false ]; then
        return 0
    fi
    
    print_header "Sending Notifications"
    
    local summary_file="$REPORTS_DIR/test-summary.json"
    if [ ! -f "$summary_file" ]; then
        print_warning "No test summary found for notifications"
        return 0
    fi
    
    # Read test results
    local results=$(cat "$summary_file")
    local status="✅ PASSED"
    
    # Check if tests failed
    if echo "$results" | grep -q '"failures": [^0]' || echo "$results" | grep -q '"errors": [^0]'; then
        status="❌ FAILED"
    fi
    
    local message="Itinerizer Test Results: $status\nSuite: $SUITE\nEnvironment: $([ "$DOCKER_MODE" = true ] && echo "Docker" || echo "Local")\nTime: $(date)"
    
    # Send to Slack
    if [ -n "$SLACK_WEBHOOK" ]; then
        print_status "Sending notification to Slack..."
        curl -X POST -H 'Content-type: application/json' \
            --data "{\"text\":\"$message\"}" \
            "$SLACK_WEBHOOK" || print_warning "Failed to send Slack notification"
    fi
    
    # Send to Discord
    if [ -n "$DISCORD_WEBHOOK" ]; then
        print_status "Sending notification to Discord..."
        curl -X POST -H 'Content-type: application/json' \
            --data "{\"content\":\"$message\"}" \
            "$DISCORD_WEBHOOK" || print_warning "Failed to send Discord notification"
    fi
}

# Cleanup function
cleanup() {
    print_debug "Cleaning up..."
    if [ "$DOCKER_MODE" = true ]; then
        docker-compose -f docker-compose.test.yml down --remove-orphans 2>/dev/null || true
    fi
}

# Trap cleanup on exit
trap cleanup EXIT

# Main execution
main() {
    print_header "Itinerizer Advanced Test Automation"
    
    cd "$PROJECT_ROOT"
    
    # Setup
    setup_directories
    validate_environment
    
    # Run tests
    local exit_code=0
    if [ "$DOCKER_MODE" = true ]; then
        run_docker_tests || exit_code=$?
    else
        run_local_tests || exit_code=$?
    fi
    
    # Post-processing
    generate_reports
    send_notifications
    
    if [ $exit_code -eq 0 ]; then
        print_success "All tests completed successfully!"
    else
        print_error "Tests failed with exit code $exit_code"
    fi
    
    return $exit_code
}

# Run main function
main "$@"