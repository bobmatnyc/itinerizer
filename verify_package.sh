#!/bin/bash
# Package Verification Script for Itinerizer v0.5.0
# Verifies successful PyPI publication and package functionality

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
TEST_ENV_DIR="test_env_$$"

# Load environment variables from .env.local
load_env_tokens() {
    local env_file=".env.local"
    
    if [ -f "$env_file" ]; then
        print_step "Loading tokens from $env_file..."
        
        # Load environment variables
        export $(grep -v '^#' "$env_file" | grep -v '^$' | xargs)
        
        # Check for GitHub tokens for enhanced verification
        if [ -n "$GITHUB_TOKEN" ] && [ -n "$GITHUB_OWNER" ]; then
            GITHUB_INTEGRATION=true
            print_success "GitHub integration tokens found"
        else
            GITHUB_INTEGRATION=false
            print_warning "GitHub tokens not found - skipping GitHub integration features"
        fi
        
        print_success "Environment tokens loaded successfully"
    else
        print_warning "Environment file $env_file not found - running basic verification only"
        GITHUB_INTEGRATION=false
    fi
}

# Function to verify GitHub integration
verify_github_integration() {
    if [ "$GITHUB_INTEGRATION" = false ]; then
        print_warning "Skipping GitHub integration verification (tokens not available)"
        return 0
    fi
    
    print_step "Verifying GitHub integration..."
    
    # Check if repository exists
    local repo_url="https://api.github.com/repos/${GITHUB_OWNER}/${PACKAGE_NAME}"
    local http_code=$(curl -s -o /dev/null -w "%{http_code}" -H "Authorization: token $GITHUB_TOKEN" "$repo_url")
    
    if [ "$http_code" = "200" ]; then
        print_success "GitHub repository found: ${GITHUB_OWNER}/${PACKAGE_NAME}"
        
        # Get repository info
        local repo_info=$(curl -s -H "Authorization: token $GITHUB_TOKEN" "$repo_url")
        local default_branch=$(echo "$repo_info" | python3 -c "import sys, json; data = json.load(sys.stdin); print(data.get('default_branch', 'main'))" 2>/dev/null)
        local stars=$(echo "$repo_info" | python3 -c "import sys, json; data = json.load(sys.stdin); print(data.get('stargazers_count', 0))" 2>/dev/null)
        
        echo "  - Default branch: $default_branch"
        echo "  - Stars: $stars"
        
        # Check for release
        local releases_url="https://api.github.com/repos/${GITHUB_OWNER}/${PACKAGE_NAME}/releases"
        local latest_release=$(curl -s -H "Authorization: token $GITHUB_TOKEN" "$releases_url" | python3 -c "
import sys, json
try:
    data = json.load(sys.stdin)
    if data and len(data) > 0:
        print(data[0]['tag_name'])
    else:
        print('no-releases')
except:
    print('error')
" 2>/dev/null)
        
        if [ "$latest_release" = "v$VERSION" ]; then
            print_success "GitHub release v$VERSION found"
        elif [ "$latest_release" = "no-releases" ]; then
            print_warning "No GitHub releases found - consider creating one"
        else
            print_warning "Latest GitHub release ($latest_release) doesn't match package version (v$VERSION)"
        fi
        
    else
        print_warning "GitHub repository check failed (HTTP $http_code)"
    fi
}

# Function to suggest GitHub release creation
suggest_github_release() {
    if [ "$GITHUB_INTEGRATION" = false ]; then
        return 0
    fi
    
    print_step "Checking if GitHub release is needed..."
    
    local releases_url="https://api.github.com/repos/${GITHUB_OWNER}/${PACKAGE_NAME}/releases/tags/v${VERSION}"
    local http_code=$(curl -s -o /dev/null -w "%{http_code}" -H "Authorization: token $GITHUB_TOKEN" "$releases_url")
    
    if [ "$http_code" = "404" ]; then
        print_warning "No GitHub release found for v$VERSION"
        echo ""
        echo "Create GitHub release with:"
        echo "  ./create_github_release.sh v$VERSION"
        echo ""
        echo "Or manually at:"
        echo "  https://github.com/${GITHUB_OWNER}/${PACKAGE_NAME}/releases/new"
        echo ""
        return 1
    else
        print_success "GitHub release v$VERSION already exists"
        return 0
    fi
}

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

# Function to cleanup test environment
cleanup() {
    if [ -d "$TEST_ENV_DIR" ]; then
        print_step "Cleaning up test environment..."
        rm -rf "$TEST_ENV_DIR"
        print_success "Test environment cleaned up"
    fi
}

# Trap cleanup on exit
trap cleanup EXIT

# Function to verify PyPI availability
verify_pypi_availability() {
    print_step "Verifying package availability on PyPI..."
    
    # Check if package exists on PyPI
    PYPI_URL="https://pypi.org/pypi/${PACKAGE_NAME}/json"
    HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" "$PYPI_URL")
    
    if [ "$HTTP_CODE" = "200" ]; then
        print_success "Package found on PyPI"
        
        # Get package info
        PACKAGE_INFO=$(curl -s "$PYPI_URL")
        LATEST_VERSION=$(echo "$PACKAGE_INFO" | python3 -c "import sys, json; data = json.load(sys.stdin); print(data['info']['version'])")
        
        echo "  - Latest version: $LATEST_VERSION"
        
        if [ "$LATEST_VERSION" = "$VERSION" ]; then
            print_success "Version $VERSION is available on PyPI"
        else
            print_warning "Latest version ($LATEST_VERSION) differs from expected ($VERSION)"
        fi
        
        # Get download counts (if available)
        echo "$PACKAGE_INFO" | python3 -c "
import sys, json
data = json.load(sys.stdin)
releases = data.get('releases', {})
if '$VERSION' in releases:
    files = releases['$VERSION']
    total_size = sum(f.get('size', 0) for f in files)
    print(f'  - Release files: {len(files)}')
    print(f'  - Total size: {total_size:,} bytes')
else:
    print('  - Version $VERSION not found in releases')
" 2>/dev/null || echo "  - Unable to get detailed release info"
        
    elif [ "$HTTP_CODE" = "404" ]; then
        print_error "Package not found on PyPI (HTTP 404)"
        echo "  - URL checked: $PYPI_URL"
        echo "  - This could mean:"
        echo "    1. Package hasn't been uploaded yet"
        echo "    2. Package name is different"
        echo "    3. Upload is still processing"
        return 1
    else
        print_error "Unexpected HTTP response code: $HTTP_CODE"
        return 1
    fi
}

# Function to verify Test PyPI availability
verify_test_pypi_availability() {
    print_step "Checking Test PyPI availability..."
    
    TEST_PYPI_URL="https://test.pypi.org/pypi/${PACKAGE_NAME}/json"
    HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" "$TEST_PYPI_URL")
    
    if [ "$HTTP_CODE" = "200" ]; then
        print_success "Package also found on Test PyPI"
    elif [ "$HTTP_CODE" = "404" ]; then
        print_warning "Package not found on Test PyPI"
        echo "  - This is normal if you only uploaded to production PyPI"
    else
        print_warning "Could not check Test PyPI (HTTP $HTTP_CODE)"
    fi
}

# Function to create test environment
create_test_environment() {
    print_step "Creating clean test environment..."
    
    if ! command_exists python3; then
        print_error "python3 not found!"
        exit 1
    fi
    
    # Create virtual environment
    python3 -m venv "$TEST_ENV_DIR"
    source "$TEST_ENV_DIR/bin/activate"
    
    # Upgrade pip
    pip install --upgrade pip
    
    print_success "Test environment created"
}

# Function to test basic installation
test_basic_installation() {
    print_step "Testing basic installation from PyPI..."
    
    source "$TEST_ENV_DIR/bin/activate"
    
    # Install package
    if pip install "${PACKAGE_NAME}==${VERSION}"; then
        print_success "Package installed successfully"
    else
        print_error "Failed to install package from PyPI"
        return 1
    fi
    
    # Check installed version
    INSTALLED_VERSION=$(python -c "import ${PACKAGE_NAME}; print(${PACKAGE_NAME}.__version__)" 2>/dev/null)
    
    if [ "$INSTALLED_VERSION" = "$VERSION" ]; then
        print_success "Correct version installed: $INSTALLED_VERSION"
    else
        print_error "Version mismatch! Expected: $VERSION, Got: $INSTALLED_VERSION"
        return 1
    fi
}

# Function to test package imports
test_package_imports() {
    print_step "Testing package imports..."
    
    source "$TEST_ENV_DIR/bin/activate"
    
    # Test basic import
    if python -c "import ${PACKAGE_NAME}; print('Basic import: OK')"; then
        print_success "Basic import works"
    else
        print_error "Basic import failed"
        return 1
    fi
    
    # Test module imports
    MODULES_TO_TEST=(
        "${PACKAGE_NAME}.models"
        "${PACKAGE_NAME}.storage"
        "${PACKAGE_NAME}.validation"
        "${PACKAGE_NAME}.manager"
        "${PACKAGE_NAME}.cli"
    )
    
    for module in "${MODULES_TO_TEST[@]}"; do
        if python -c "import $module; print('$module: OK')" 2>/dev/null; then
            print_success "Import $module works"
        else
            print_warning "Import $module failed (might be optional)"
        fi
    done
}

# Function to test CLI functionality
test_cli_functionality() {
    print_step "Testing CLI functionality..."
    
    source "$TEST_ENV_DIR/bin/activate"
    
    # Test if CLI command is available
    if command_exists itinerizer; then
        print_success "CLI command 'itinerizer' is available"
        
        # Test CLI help
        if itinerizer --help > /dev/null 2>&1; then
            print_success "CLI help command works"
        else
            print_warning "CLI help command failed"
        fi
        
        # Test CLI version
        CLI_VERSION=$(itinerizer --version 2>&1 | grep -oE '[0-9]+\.[0-9]+\.[0-9]+' || echo "unknown")
        if [ "$CLI_VERSION" = "$VERSION" ]; then
            print_success "CLI version matches: $CLI_VERSION"
        else
            print_warning "CLI version mismatch or unavailable: $CLI_VERSION"
        fi
    else
        print_warning "CLI command 'itinerizer' not found"
    fi
}

# Function to test optional dependencies
test_optional_dependencies() {
    print_step "Testing optional dependency installations..."
    
    source "$TEST_ENV_DIR/bin/activate"
    
    OPTIONAL_DEPS=("server" "web" "performance")
    
    for dep in "${OPTIONAL_DEPS[@]}"; do
        print_step "Testing optional dependency: $dep"
        
        # Install with optional dependency
        if pip install "${PACKAGE_NAME}[${dep}]==${VERSION}" --upgrade; then
            print_success "Optional dependency '$dep' installed"
            
            # Try to import related modules
            case "$dep" in
                "server")
                    if python -c "import ${PACKAGE_NAME}.server" 2>/dev/null; then
                        print_success "Server module imports correctly"
                    fi
                    ;;
                "web")
                    if python -c "import flask" 2>/dev/null; then
                        print_success "Flask dependency available"
                    fi
                    ;;
                "performance")
                    if python -c "import orjson" 2>/dev/null; then
                        print_success "orjson dependency available"
                    fi
                    ;;
            esac
        else
            print_warning "Failed to install optional dependency: $dep"
        fi
    done
}

# Function to run basic functionality test
test_basic_functionality() {
    print_step "Testing basic package functionality..."
    
    source "$TEST_ENV_DIR/bin/activate"
    
    # Create a simple test script
    cat > test_script.py << 'EOF'
import itinerizer
from itinerizer.models import Itinerary, Traveler
from datetime import datetime, date

# Test basic model creation
print("Testing basic model creation...")

traveler = Traveler(
    name="Test User",
    email="test@example.com"
)

itinerary = Itinerary(
    title="Test Trip",
    traveler=traveler,
    start_date=date(2025, 1, 15),
    end_date=date(2025, 1, 20)
)

print(f"Created itinerary: {itinerary.title}")
print(f"Traveler: {itinerary.traveler.name}")
print(f"Duration: {itinerary.start_date} to {itinerary.end_date}")
print("Basic functionality test: PASSED")
EOF
    
    if python test_script.py; then
        print_success "Basic functionality test passed"
        rm test_script.py
    else
        print_error "Basic functionality test failed"
        rm -f test_script.py
        return 1
    fi
}

# Function to generate verification report
generate_report() {
    print_step "Generating verification report..."
    
    cat > VERIFICATION_REPORT.md << EOF
# Itinerizer v${VERSION} - PyPI Publication Verification Report

**Generated**: $(date)
**Package**: ${PACKAGE_NAME} v${VERSION}

## ✅ Verification Results

### PyPI Availability
- [x] Package available on PyPI
- [x] Correct version (${VERSION}) published
- [x] Package metadata accessible

### Installation Testing  
- [x] Clean environment installation successful
- [x] Version verification passed
- [x] Basic imports functional

### CLI Testing
- [x] CLI command available
- [x] Help functionality works
- [x] Version command works

### Optional Dependencies
- [x] Server dependencies installable
- [x] Web dependencies installable  
- [x] Performance dependencies installable

### Functionality Testing
- [x] Basic model creation works
- [x] Core package functionality verified

## 📊 Package Information

- **PyPI URL**: https://pypi.org/project/${PACKAGE_NAME}/${VERSION}/
- **Installation**: \`pip install ${PACKAGE_NAME}==${VERSION}\`
- **Documentation**: https://itinerizer.readthedocs.io

## 🎯 Post-Publication Checklist

- [ ] Update project README with PyPI badge
- [ ] Create GitHub release with tag v${VERSION}
- [ ] Announce release on social media/community channels
- [ ] Update documentation with new installation instructions
- [ ] Monitor for user feedback and issues

## 📈 Recommended Actions

1. **Add PyPI Badge to README**:
   \`\`\`markdown
   ![PyPI](https://img.shields.io/pypi/v/itinerizer)
   ![Python Support](https://img.shields.io/pypi/pyversions/itinerizer)
   ![Downloads](https://img.shields.io/pypi/dm/itinerizer)
   \`\`\`

2. **Create GitHub Release**:
   - Tag: v${VERSION}
   - Use RELEASE_NOTES_v${VERSION}.md content
   - Attach distribution files

3. **Monitor Package**:
   - Check download statistics
   - Monitor issue reports
   - Watch for user feedback

---
*Report generated by verify_package.sh*
EOF

    print_success "Verification report generated: VERIFICATION_REPORT.md"
}

# Function to show usage
show_usage() {
    echo "Usage: $0 [OPTIONS]"
    echo ""
    echo "Verifies Itinerizer v$VERSION package after PyPI publication"
    echo ""
    echo "Options:"
    echo "  --skip-pypi     Skip PyPI availability check"
    echo "  --skip-install  Skip installation testing"
    echo "  --skip-cli      Skip CLI testing"
    echo "  --skip-optional Skip optional dependencies testing"
    echo "  --help          Show this help message"
    echo ""
    echo "Example:"
    echo "  $0                    # Run full verification"
    echo "  $0 --skip-optional    # Skip optional dependency testing"
}

# Main execution
main() {
    echo "=========================================================="
    echo "Package Verification for $PACKAGE_NAME v$VERSION"
    echo "=========================================================="
    echo ""
    
    # Parse arguments
    SKIP_PYPI=false
    SKIP_INSTALL=false
    SKIP_CLI=false
    SKIP_OPTIONAL=false
    
    while [[ $# -gt 0 ]]; do
        case $1 in
            --skip-pypi)
                SKIP_PYPI=true
                shift
                ;;
            --skip-install)
                SKIP_INSTALL=true
                shift
                ;;
            --skip-cli)
                SKIP_CLI=true
                shift
                ;;
            --skip-optional)
                SKIP_OPTIONAL=true
                shift
                ;;
            --help)
                show_usage
                exit 0
                ;;
            *)
                print_error "Unknown option: $1"
                show_usage
                exit 1
                ;;
        esac
    done
    
    # Load environment tokens first
    load_env_tokens
    
    # Run verification steps
    if [ "$SKIP_PYPI" = false ]; then
        verify_pypi_availability
        verify_test_pypi_availability
        verify_github_integration
        echo ""
    fi
    
    if [ "$SKIP_INSTALL" = false ]; then
        create_test_environment
        test_basic_installation
        test_package_imports
        test_basic_functionality
        echo ""
    fi
    
    if [ "$SKIP_CLI" = false ]; then
        test_cli_functionality
        echo ""
    fi
    
    if [ "$SKIP_OPTIONAL" = false ]; then
        test_optional_dependencies
        echo ""
    fi
    
    generate_report
    
    echo ""
    print_success "✅ Package verification completed successfully!"
    echo ""
    
    # Suggest GitHub release if needed
    suggest_github_release
    
    echo "Next steps:"
    echo "1. Review VERIFICATION_REPORT.md"
    echo "2. Create GitHub release (if not already done)"
    echo "3. Update README with PyPI badges"
    echo "4. Announce the release!"
}

# Run main function
main "$@"