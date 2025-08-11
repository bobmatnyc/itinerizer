#!/bin/bash

# Setup script for pre-commit hooks and development environment
# Run this script after cloning the repository to set up the development environment

set -e  # Exit on error

echo "================================================"
echo "Itinerizer Development Environment Setup"
echo "================================================"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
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

# Check if Python is installed
print_status "Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    print_error "Python 3 is not installed. Please install Python 3.9 or later."
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
print_success "Python $PYTHON_VERSION found"

# Check if pip is installed
print_status "Checking pip installation..."
if ! command -v pip3 &> /dev/null; then
    print_error "pip3 is not installed. Please install pip."
    exit 1
fi

# Install/upgrade pip
print_status "Upgrading pip..."
python3 -m pip install --upgrade pip

# Install pre-commit
print_status "Installing pre-commit..."
python3 -m pip install pre-commit

# Install project dependencies
print_status "Installing project dependencies..."
pip3 install -r requirements.txt

# Install test dependencies
print_status "Installing test dependencies..."
pip3 install -r tests/requirements.txt

# Install web UI dependencies
if [ -f "web_ui/requirements.txt" ]; then
    print_status "Installing web UI dependencies..."
    pip3 install -r web_ui/requirements.txt
fi

# Install additional development tools
print_status "Installing development tools..."
pip3 install black flake8 mypy pylint bandit safety isort yamllint

# Install pre-commit hooks
print_status "Installing pre-commit hooks..."
pre-commit install

# Install pre-push hooks
print_status "Installing pre-push hooks..."
pre-commit install --hook-type pre-push

# Install commit-msg hooks
print_status "Installing commit-msg hooks..."
pre-commit install --hook-type commit-msg

# Make test runner executable
print_status "Making test runner executable..."
chmod +x run_tests.sh

# Create .gitignore if it doesn't exist
if [ ! -f ".gitignore" ]; then
    print_status "Creating .gitignore file..."
    cat > .gitignore << EOF
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
share/python-wheels/
*.egg-info/
.installed.cfg
*.egg
MANIFEST

# Virtual environments
.env
.venv
env/
venv/
ENV/
env.bak/
venv.bak/

# IDEs
.vscode/
.idea/
*.swp
*.swo
*~

# Testing
.coverage
.coverage.*
.cache
.pytest_cache/
htmlcov/
.tox/
coverage.xml
*.cover
*.py,cover
.hypothesis/

# Logs
*.log
logs/

# OS
.DS_Store
.DS_Store?
._*
.Spotlight-V100
.Trashes
ehthumbs.db
Thumbs.db

# Project specific
data/itineraries/
data/backups/
test_screenshots/
flask_session/
uploads/
*.db
*.sqlite
*.sqlite3

# Temporary files
tmp/
temp/
*.tmp
*.bak

# Security
.env
.env.local
.env.production
secrets.json
EOF
    print_success "Created .gitignore file"
fi

# Create .env.example if it doesn't exist
if [ ! -f ".env.example" ]; then
    print_status "Creating .env.example file..."
    cat > .env.example << EOF
# Environment Configuration Example
# Copy this file to .env and fill in your values

# Flask Configuration
FLASK_ENV=development
FLASK_DEBUG=true
SECRET_KEY=your-secret-key-here

# API Configuration
API_HOST=localhost
API_PORT=8000

# Web UI Configuration
WEB_UI_HOST=localhost
WEB_UI_PORT=5000

# Testing Configuration
TEST_DATA_PATH=tests/fixtures
COVERAGE_THRESHOLD=80

# OpenRouter API (for NLP features)
OPENROUTER_API_KEY=your-api-key-here
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1

# Logging
LOG_LEVEL=INFO
LOG_FILE=app.log
EOF
    print_success "Created .env.example file"
fi

# Run initial pre-commit on all files
print_status "Running initial pre-commit checks on all files..."
if pre-commit run --all-files; then
    print_success "Pre-commit checks passed!"
else
    print_warning "Some pre-commit checks failed. This is normal for the first run."
    print_warning "Files have been automatically fixed where possible."
    print_warning "Please review the changes and commit them."
fi

# Run a quick test to verify setup
print_status "Running quick test to verify setup..."
if ./run_tests.sh --unit --verbose; then
    print_success "Test suite is working correctly!"
else
    print_warning "Some tests failed. This might be expected if the project is not fully set up."
fi

# Display setup summary
echo ""
echo "================================================"
print_success "Development environment setup complete!"
echo "================================================"
echo ""
echo "Next steps:"
echo "1. Review and customize .env file (copy from .env.example)"
echo "2. Run 'make test' to execute the full test suite"
echo "3. Run 'make lint' to check code quality"
echo "4. Start developing! Pre-commit hooks will run automatically."
echo ""
echo "Available commands:"
echo "  make test          - Run all tests"
echo "  make test-unit     - Run unit tests only"
echo "  make test-e2e      - Run end-to-end tests"
echo "  make lint          - Run code quality checks"
echo "  make format        - Format code with Black"
echo "  make coverage      - Generate coverage report"
echo "  make clean         - Clean up temporary files"
echo ""
echo "Pre-commit hooks are now active:"
echo "  - Code formatting (Black, isort)"
echo "  - Linting (flake8, mypy)"
echo "  - Security scanning (bandit)"
echo "  - Test execution (on pre-push)"
echo ""
print_success "Happy coding! 🚀"