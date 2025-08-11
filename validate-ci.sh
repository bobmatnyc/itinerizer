#!/bin/bash

# CI/CD Pipeline Validation Script for Itinerizer
# This script validates the complete CI/CD setup locally before pushing to GitHub

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
VALIDATION_LOG="validation-results.log"
ERROR_COUNT=0

# Function to print colored output
print_header() {
    echo ""
    echo "================================================"
    echo -e "${BLUE}$1${NC}"
    echo "================================================"
}

print_status() {
    echo -e "${BLUE}[INFO]${NC} $1" | tee -a "$VALIDATION_LOG"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1" | tee -a "$VALIDATION_LOG"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1" | tee -a "$VALIDATION_LOG"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1" | tee -a "$VALIDATION_LOG"
    ((ERROR_COUNT++))
}

# Initialize validation log
echo "CI/CD Pipeline Validation Report" > "$VALIDATION_LOG"
echo "Started: $(date)" >> "$VALIDATION_LOG"
echo "=================================" >> "$VALIDATION_LOG"

print_header "Validating Itinerizer CI/CD Pipeline Setup"

# 1. Validate project structure
print_header "1. Project Structure Validation"

required_files=(
    ".github/workflows/ci.yml"
    ".github/workflows/scheduled.yml"
    ".pre-commit-config.yaml"
    "Makefile"
    "docker/Dockerfile"
    "docker/Dockerfile.test"
    "docker/Dockerfile.dev"
    "docker-compose.yml"
    "docker-compose.test.yml"
    "pytest.ini"
    "run_tests.sh"
    "setup-hooks.sh"
    "scripts/test-automation.sh"
    "scripts/coverage-tracker.py"
    ".pylintrc"
    ".dockerignore"
)

print_status "Checking required files..."
for file in "${required_files[@]}"; do
    if [ -f "$file" ]; then
        print_success "Found: $file"
    else
        print_error "Missing: $file"
    fi
done

# 2. Validate Python environment
print_header "2. Python Environment Validation"

print_status "Checking Python installation..."
if command -v python3 &> /dev/null; then
    python_version=$(python3 --version)
    print_success "Python found: $python_version"
else
    print_error "Python 3 not found"
fi

print_status "Checking pip installation..."
if command -v pip3 &> /dev/null; then
    print_success "pip3 found"
else
    print_error "pip3 not found"
fi

# 3. Validate dependencies
print_header "3. Dependencies Validation"

print_status "Checking project dependencies..."
if [ -f "requirements.txt" ]; then
    print_success "requirements.txt found"
    
    # Try to install dependencies in dry-run mode
    if pip3 install --dry-run -r requirements.txt > /dev/null 2>&1; then
        print_success "Main dependencies are installable"
    else
        print_warning "Some main dependencies may have issues"
    fi
else
    print_error "requirements.txt not found"
fi

print_status "Checking test dependencies..."
if [ -f "tests/requirements.txt" ]; then
    print_success "tests/requirements.txt found"
    
    if pip3 install --dry-run -r tests/requirements.txt > /dev/null 2>&1; then
        print_success "Test dependencies are installable"
    else
        print_warning "Some test dependencies may have issues"
    fi
else
    print_error "tests/requirements.txt not found"
fi

# 4. Validate Docker setup
print_header "4. Docker Setup Validation"

if command -v docker &> /dev/null; then
    print_success "Docker found"
    
    if docker info > /dev/null 2>&1; then
        print_success "Docker daemon is running"
    else
        print_warning "Docker daemon is not running"
    fi
else
    print_warning "Docker not found - Docker tests will be skipped"
fi

if command -v docker-compose &> /dev/null; then
    print_success "Docker Compose found"
else
    print_warning "Docker Compose not found"
fi

# Validate Dockerfiles
print_status "Validating Dockerfiles..."
dockerfiles=(
    "docker/Dockerfile"
    "docker/Dockerfile.test"
    "docker/Dockerfile.dev"
)

for dockerfile in "${dockerfiles[@]}"; do
    if [ -f "$dockerfile" ]; then
        if docker build -f "$dockerfile" --no-cache -t "validation-test:latest" . > /dev/null 2>&1; then
            print_success "Dockerfile valid: $dockerfile"
            docker rmi "validation-test:latest" > /dev/null 2>&1 || true
        else
            print_error "Dockerfile invalid: $dockerfile"
        fi
    else
        print_error "Dockerfile not found: $dockerfile"
    fi
done

# 5. Validate GitHub Actions workflows
print_header "5. GitHub Actions Workflows Validation"

if command -v act &> /dev/null; then
    print_status "act found - validating workflows locally"
    
    if act --list > /dev/null 2>&1; then
        print_success "GitHub Actions workflows are syntactically valid"
    else
        print_warning "GitHub Actions workflows may have syntax issues"
    fi
else
    print_warning "act not found - cannot validate workflows locally"
    print_status "Install act to validate GitHub Actions locally: https://github.com/nektos/act"
fi

# Check workflow files syntax
workflow_files=(
    ".github/workflows/ci.yml"
    ".github/workflows/scheduled.yml"
)

for workflow in "${workflow_files[@]}"; do
    if [ -f "$workflow" ]; then
        if python3 -c "import yaml; yaml.safe_load(open('$workflow'))" 2>/dev/null; then
            print_success "YAML syntax valid: $workflow"
        else
            print_error "YAML syntax error: $workflow"
        fi
    fi
done

# 6. Validate pre-commit hooks
print_header "6. Pre-commit Hooks Validation"

if command -v pre-commit &> /dev/null; then
    print_success "pre-commit found"
    
    if pre-commit validate-config > /dev/null 2>&1; then
        print_success "pre-commit configuration is valid"
    else
        print_error "pre-commit configuration is invalid"
    fi
    
    # Try to install hooks in dry-run mode
    print_status "Testing pre-commit hook installation..."
    if pre-commit install --install-hooks > /dev/null 2>&1; then
        print_success "Pre-commit hooks can be installed"
    else
        print_warning "Pre-commit hooks installation may have issues"
    fi
else
    print_warning "pre-commit not found - install with: pip install pre-commit"
fi

# 7. Validate test configuration
print_header "7. Test Configuration Validation"

if [ -f "pytest.ini" ]; then
    print_success "pytest.ini found"
    
    # Validate pytest configuration
    if python3 -m pytest --collect-only > /dev/null 2>&1; then
        print_success "pytest configuration is valid"
    else
        print_warning "pytest configuration may have issues"
    fi
else
    print_error "pytest.ini not found"
fi

# Check if tests can be discovered
print_status "Checking test discovery..."
if [ -d "tests" ]; then
    test_count=$(find tests -name "test_*.py" | wc -l)
    if [ "$test_count" -gt 0 ]; then
        print_success "Found $test_count test files"
    else
        print_warning "No test files found"
    fi
else
    print_error "tests directory not found"
fi

# 8. Validate Makefile
print_header "8. Makefile Validation"

if [ -f "Makefile" ]; then
    print_success "Makefile found"
    
    # Check if make is available
    if command -v make &> /dev/null; then
        print_success "make command found"
        
        # Test make help
        if make help > /dev/null 2>&1; then
            print_success "Makefile help target works"
        else
            print_warning "Makefile help target may have issues"
        fi
    else
        print_error "make command not found"
    fi
else
    print_error "Makefile not found"
fi

# 9. Run basic tests
print_header "9. Basic Test Execution"

if [ -x "run_tests.sh" ]; then
    print_status "Running basic test validation..."
    
    # Run a quick test to ensure the test runner works
    if ./run_tests.sh --unit --verbose --coverage 50 > /dev/null 2>&1; then
        print_success "Basic test execution successful"
    else
        print_warning "Basic test execution had issues - check test environment"
    fi
else
    print_error "run_tests.sh not found or not executable"
fi

# 10. Validate scripts
print_header "10. Scripts Validation"

scripts=(
    "setup-hooks.sh"
    "scripts/test-automation.sh"
    "scripts/coverage-tracker.py"
)

for script in "${scripts[@]}"; do
    if [ -f "$script" ]; then
        if [ -x "$script" ]; then
            print_success "Script found and executable: $script"
        else
            print_warning "Script found but not executable: $script"
        fi
    else
        print_error "Script not found: $script"
    fi
done

# 11. Security validation
print_header "11. Security Validation"

print_status "Checking for security configuration..."

if grep -q "bandit" .pre-commit-config.yaml 2>/dev/null; then
    print_success "Bandit security scanning configured"
else
    print_warning "Bandit security scanning not configured"
fi

if grep -q "safety" .pre-commit-config.yaml 2>/dev/null; then
    print_success "Safety dependency checking configured"
else
    print_warning "Safety dependency checking not configured"
fi

# Check for secrets in configuration
print_status "Checking for potential secrets in config files..."
if grep -i -E "(password|secret|key|token)" .github/workflows/*.yml 2>/dev/null | grep -v "secrets\." | grep -v "env\." > /dev/null; then
    print_error "Potential hardcoded secrets found in workflows"
else
    print_success "No hardcoded secrets found in workflows"
fi

# 12. Performance validation
print_header "12. Performance Configuration Validation"

if grep -q "benchmark" pytest.ini 2>/dev/null; then
    print_success "Performance testing configured"
else
    print_warning "Performance testing not configured"
fi

if command -v locust &> /dev/null; then
    print_success "Locust load testing tool found"
else
    print_warning "Locust load testing tool not found"
fi

# 13. Documentation validation
print_header "13. Documentation Validation"

docs_files=(
    "README.md"
    "docs/travel-readme.md"
    "tests/TEST_DOCUMENTATION.md"
)

for doc in "${docs_files[@]}"; do
    if [ -f "$doc" ]; then
        print_success "Documentation found: $doc"
    else
        print_warning "Documentation missing: $doc"
    fi
done

# 14. Final validation summary
print_header "14. Validation Summary"

echo ""
echo "Validation completed at: $(date)" >> "$VALIDATION_LOG"
echo "Total errors found: $ERROR_COUNT" >> "$VALIDATION_LOG"

if [ "$ERROR_COUNT" -eq 0 ]; then
    print_success "🎉 All validations passed! CI/CD pipeline is ready."
    echo ""
    echo "Next steps:"
    echo "1. Run 'make setup' to install development dependencies"
    echo "2. Run 'make test' to execute the full test suite"
    echo "3. Run 'make validate' to run all quality checks"
    echo "4. Commit and push to trigger CI/CD pipeline"
elif [ "$ERROR_COUNT" -le 5 ]; then
    print_warning "⚠️  Minor issues found ($ERROR_COUNT errors). CI/CD pipeline should work but may need attention."
else
    print_error "❌ Significant issues found ($ERROR_COUNT errors). Please fix before proceeding."
    echo ""
    echo "Common fixes:"
    echo "1. Run 'make install-dev' to install missing dependencies"
    echo "2. Run 'make setup' to configure the development environment"
    echo "3. Check and fix file permissions with 'chmod +x <script>'"
fi

echo ""
echo "Detailed validation log saved to: $VALIDATION_LOG"

# Exit with error code if critical issues found
if [ "$ERROR_COUNT" -gt 10 ]; then
    exit 1
fi

exit 0