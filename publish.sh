#!/bin/bash
# PyPI Publication Script for Itinerizer v0.5.0
# Usage: ./publish.sh [test|prod]

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
PACKAGE_NAME="itinerizer"
VERSION="0.5.0"
DIST_DIR="dist"

# Load environment variables from .env.local
load_env_tokens() {
    local env_file=".env.local"
    
    if [ -f "$env_file" ]; then
        print_step "Loading tokens from $env_file..."
        
        # Load environment variables
        export $(grep -v '^#' "$env_file" | grep -v '^$' | xargs)
        
        # Verify required tokens
        if [ -z "$PYPI_TOKEN" ]; then
            print_error "PYPI_TOKEN not found in $env_file"
            exit 1
        fi
        
        if [ -z "$GITHUB_TOKEN" ]; then
            print_warning "GITHUB_TOKEN not found in $env_file (needed for GitHub releases)"
        fi
        
        if [ -z "$GITHUB_OWNER" ]; then
            print_warning "GITHUB_OWNER not found in $env_file (needed for GitHub releases)"
        fi
        
        print_success "Environment tokens loaded successfully"
    else
        print_error "Environment file $env_file not found!"
        echo "Please create .env.local with the following variables:"
        echo "PYPI_TOKEN=your_pypi_token_here"
        echo "GITHUB_TOKEN=your_github_token_here"
        echo "GITHUB_OWNER=your_github_username_here"
        exit 1
    fi
}

# Cleanup function
cleanup() {
    restore_pypirc
}

# Set up cleanup on exit
trap cleanup EXIT

# Function to print colored output
print_step() {
    echo -e "${BLUE}[STEP]${NC} $1"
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

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Function to validate distributions
validate_distributions() {
    print_step "Validating distribution files..."
    
    if [ ! -d "$DIST_DIR" ]; then
        print_error "Distribution directory '$DIST_DIR' not found!"
        exit 1
    fi
    
    WHEEL_FILE="$DIST_DIR/${PACKAGE_NAME}-${VERSION}-py3-none-any.whl"
    TARBALL_FILE="$DIST_DIR/${PACKAGE_NAME}-${VERSION}.tar.gz"
    
    if [ ! -f "$WHEEL_FILE" ]; then
        print_error "Wheel file not found: $WHEEL_FILE"
        exit 1
    fi
    
    if [ ! -f "$TARBALL_FILE" ]; then
        print_error "Source distribution not found: $TARBALL_FILE"
        exit 1
    fi
    
    print_success "Distribution files found:"
    ls -la "$DIST_DIR"/${PACKAGE_NAME}-${VERSION}*
    
    # Check file sizes
    WHEEL_SIZE=$(stat -f%z "$WHEEL_FILE" 2>/dev/null || stat -c%s "$WHEEL_FILE" 2>/dev/null)
    TARBALL_SIZE=$(stat -f%z "$TARBALL_FILE" 2>/dev/null || stat -c%s "$TARBALL_FILE" 2>/dev/null)
    
    # Format file sizes (use numfmt if available, otherwise show raw bytes)
    if command_exists numfmt; then
        echo "  - Wheel size: $(numfmt --to=iec $WHEEL_SIZE)B"
        echo "  - Tarball size: $(numfmt --to=iec $TARBALL_SIZE)B"
    else
        echo "  - Wheel size: ${WHEEL_SIZE} bytes"
        echo "  - Tarball size: ${TARBALL_SIZE} bytes"
    fi
}

# Function to run twine check
run_twine_check() {
    print_step "Running twine check..."
    
    if ! command_exists twine; then
        print_error "twine not found! Install it with: pip install twine"
        exit 1
    fi
    
    if twine check "$DIST_DIR"/${PACKAGE_NAME}-${VERSION}*; then
        print_success "All distribution files passed twine check"
    else
        print_error "twine check failed! Fix the issues before publishing."
        exit 1
    fi
}

# Function to setup PyPI authentication using environment tokens
setup_pypi_auth() {
    print_step "Setting up PyPI authentication..."
    
    # Create temporary .pypirc with environment tokens
    local temp_pypirc="$HOME/.pypirc.temp"
    
    cat > "$temp_pypirc" << EOF
[distutils]
index-servers = 
    pypi
    testpypi

[pypi]
repository = https://upload.pypi.org/legacy/
username = __token__
password = $PYPI_TOKEN

[testpypi]
repository = https://test.pypi.org/legacy/
username = __token__
password = $PYPI_TOKEN
EOF

    # Backup existing .pypirc if it exists
    if [ -f "$HOME/.pypirc" ]; then
        cp "$HOME/.pypirc" "$HOME/.pypirc.backup"
        print_step "Backed up existing .pypirc to .pypirc.backup"
    fi
    
    # Use the temporary configuration
    mv "$temp_pypirc" "$HOME/.pypirc"
    chmod 600 "$HOME/.pypirc"
    
    print_success "PyPI authentication configured using environment tokens"
}

# Function to restore original .pypirc
restore_pypirc() {
    if [ -f "$HOME/.pypirc.backup" ]; then
        mv "$HOME/.pypirc.backup" "$HOME/.pypirc"
        print_step "Restored original .pypirc configuration"
    fi
}

# Function to publish to Test PyPI
publish_to_test() {
    print_step "Publishing to Test PyPI..."
    
    print_warning "This will upload $PACKAGE_NAME v$VERSION to Test PyPI"
    read -p "Continue? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "Publication cancelled."
        exit 0
    fi
    
    twine upload --repository testpypi "$DIST_DIR"/${PACKAGE_NAME}-${VERSION}*
    
    if [ $? -eq 0 ]; then
        print_success "Successfully uploaded to Test PyPI!"
        echo ""
        echo "Test the installation with:"
        echo "  pip install --index-url https://test.pypi.org/simple/ --extra-index-url https://pypi.org/simple/ $PACKAGE_NAME==$VERSION"
        echo ""
        echo "View on Test PyPI:"
        echo "  https://test.pypi.org/project/$PACKAGE_NAME/$VERSION/"
    else
        print_error "Failed to upload to Test PyPI!"
        exit 1
    fi
}

# Function to publish to production PyPI
publish_to_production() {
    print_step "Publishing to Production PyPI..."
    
    print_warning "⚠️  THIS WILL UPLOAD $PACKAGE_NAME v$VERSION TO PRODUCTION PyPI ⚠️"
    print_warning "This action CANNOT be undone. The version number cannot be reused."
    echo ""
    read -p "Are you absolutely sure? Type 'YES' to continue: " -r
    if [[ $REPLY != "YES" ]]; then
        echo "Publication cancelled."
        exit 0
    fi
    
    twine upload --repository pypi "$DIST_DIR"/${PACKAGE_NAME}-${VERSION}*
    
    if [ $? -eq 0 ]; then
        print_success "Successfully uploaded to PyPI!"
        echo ""
        echo "Install the package with:"
        echo "  pip install $PACKAGE_NAME==$VERSION"
        echo ""
        echo "View on PyPI:"
        echo "  https://pypi.org/project/$PACKAGE_NAME/$VERSION/"
    else
        print_error "Failed to upload to PyPI!"
        exit 1
    fi
}

# Function to show usage
show_usage() {
    echo "Usage: $0 [test|prod]"
    echo ""
    echo "Commands:"
    echo "  test    Upload to Test PyPI (recommended first)"
    echo "  prod    Upload to Production PyPI"
    echo ""
    echo "Examples:"
    echo "  $0 test     # Test the upload process"
    echo "  $0 prod     # Upload to production PyPI"
    echo ""
    echo "Prerequisites:"
    echo "  1. Built distributions in $DIST_DIR/"
    echo "  2. Configured .env.local with PYPI_TOKEN"
    echo "  3. Installed twine (pip install twine)"
    echo ""
    echo "Environment Setup:"
    echo "  Create .env.local with:"
    echo "    PYPI_TOKEN=your_pypi_token_here"
    echo "    GITHUB_TOKEN=your_github_token_here (optional)"
    echo "    GITHUB_OWNER=your_github_username_here (optional)"
}

# Main execution
main() {
    echo "=================================================="
    echo "PyPI Publication Script for $PACKAGE_NAME v$VERSION"
    echo "=================================================="
    echo ""
    
    # Parse arguments
    if [ $# -eq 0 ]; then
        show_usage
        exit 1
    fi
    
    case "$1" in
        test)
            TARGET="Test PyPI"
            UPLOAD_FUNC="publish_to_test"
            ;;
        prod)
            TARGET="Production PyPI"
            UPLOAD_FUNC="publish_to_production"
            ;;
        -h|--help)
            show_usage
            exit 0
            ;;
        *)
            print_error "Invalid argument: $1"
            show_usage
            exit 1
            ;;
    esac
    
    echo "Target: $TARGET"
    echo ""
    
    # Load environment tokens
    load_env_tokens
    
    # Pre-flight checks
    validate_distributions
    run_twine_check
    setup_pypi_auth
    
    echo ""
    print_step "All pre-flight checks passed!"
    echo ""
    
    # Execute upload
    $UPLOAD_FUNC
}

# Run main function
main "$@"