#!/bin/bash
# GitHub Release Creation Script for Itinerizer v0.5.0
# Usage: ./create_github_release.sh [tag_name] [--draft] [--prerelease]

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
        if [ -z "$GITHUB_TOKEN" ]; then
            print_error "GITHUB_TOKEN not found in $env_file"
            exit 1
        fi
        
        if [ -z "$GITHUB_OWNER" ]; then
            print_error "GITHUB_OWNER not found in $env_file"
            exit 1
        fi
        
        print_success "GitHub tokens loaded successfully"
    else
        print_error "Environment file $env_file not found!"
        echo "Please create .env.local with the following variables:"
        echo "GITHUB_TOKEN=your_github_token_here"
        echo "GITHUB_OWNER=your_github_username_here"
        exit 1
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

# Function to verify repository exists
verify_repository() {
    print_step "Verifying GitHub repository..."
    
    local repo_url="https://api.github.com/repos/${GITHUB_OWNER}/${PACKAGE_NAME}"
    local http_code=$(curl -s -o /dev/null -w "%{http_code}" -H "Authorization: token $GITHUB_TOKEN" "$repo_url")
    
    if [ "$http_code" = "200" ]; then
        print_success "Repository ${GITHUB_OWNER}/${PACKAGE_NAME} found"
    else
        print_error "Repository not found or access denied (HTTP $http_code)"
        exit 1
    fi
}

# Function to check if tag exists
check_tag_exists() {
    local tag="$1"
    print_step "Checking if tag $tag exists..."
    
    local tag_url="https://api.github.com/repos/${GITHUB_OWNER}/${PACKAGE_NAME}/git/ref/tags/${tag#v}"
    local http_code=$(curl -s -o /dev/null -w "%{http_code}" -H "Authorization: token $GITHUB_TOKEN" "$tag_url")
    
    if [ "$http_code" = "200" ]; then
        print_success "Tag $tag exists"
        return 0
    else
        print_warning "Tag $tag does not exist - will be created with the release"
        return 1
    fi
}

# Function to check if release already exists
check_release_exists() {
    local tag="$1"
    print_step "Checking if release for $tag already exists..."
    
    local release_url="https://api.github.com/repos/${GITHUB_OWNER}/${PACKAGE_NAME}/releases/tags/${tag}"
    local http_code=$(curl -s -o /dev/null -w "%{http_code}" -H "Authorization: token $GITHUB_TOKEN" "$release_url")
    
    if [ "$http_code" = "200" ]; then
        print_warning "Release for $tag already exists"
        return 0
    else
        print_success "Release for $tag does not exist - can proceed"
        return 1
    fi
}

# Function to get release notes
get_release_notes() {
    local tag="$1"
    local version="${tag#v}"
    
    print_step "Getting release notes..."
    
    # Look for release notes file
    local release_notes_file="RELEASE_NOTES_v${version}.md"
    
    if [ -f "$release_notes_file" ]; then
        print_success "Using release notes from $release_notes_file"
        cat "$release_notes_file"
    elif [ -f "CHANGELOG.md" ]; then
        print_warning "Release notes file not found, extracting from CHANGELOG.md"
        # Extract section for this version from CHANGELOG
        python3 << EOF
import re
with open("CHANGELOG.md", "r") as f:
    content = f.read()

# Find the section for version $version
pattern = r"## \[?${version}\]?.*?\n(.*?)(?=\n## |\nUnreleased|\Z)"
match = re.search(pattern, content, re.DOTALL)

if match:
    print(match.group(1).strip())
else:
    print("### Changes in version ${version}\n\n- Package published to PyPI\n- See commit history for detailed changes")
EOF
    else
        print_warning "No release notes found, using default"
        echo "### Changes in version ${version}"
        echo ""
        echo "- Package published to PyPI"
        echo "- See commit history for detailed changes"
        echo ""
        echo "**Installation:**"
        echo "\`\`\`bash"
        echo "pip install ${PACKAGE_NAME}==${version}"
        echo "\`\`\`"
    fi
}

# Function to find distribution files
find_distribution_files() {
    print_step "Finding distribution files..."
    
    if [ ! -d "$DIST_DIR" ]; then
        print_warning "Distribution directory not found - release will be created without assets"
        return 1
    fi
    
    local wheel_file="$DIST_DIR/${PACKAGE_NAME}-${VERSION}-py3-none-any.whl"
    local tarball_file="$DIST_DIR/${PACKAGE_NAME}-${VERSION}.tar.gz"
    
    DIST_FILES=()
    
    if [ -f "$wheel_file" ]; then
        DIST_FILES+=("$wheel_file")
        print_success "Found wheel file: $wheel_file"
    fi
    
    if [ -f "$tarball_file" ]; then
        DIST_FILES+=("$tarball_file")
        print_success "Found tarball file: $tarball_file"
    fi
    
    if [ ${#DIST_FILES[@]} -eq 0 ]; then
        print_warning "No distribution files found in $DIST_DIR"
        return 1
    fi
    
    return 0
}

# Function to create GitHub release
create_github_release() {
    local tag="$1"
    local is_draft="$2"
    local is_prerelease="$3"
    
    print_step "Creating GitHub release $tag..."
    
    # Get release notes
    local release_notes=$(get_release_notes "$tag")
    
    # Create release JSON payload
    local release_json=$(cat << EOF
{
    "tag_name": "$tag",
    "target_commitish": "main",
    "name": "$PACKAGE_NAME $tag",
    "body": $(echo "$release_notes" | python3 -c "import sys, json; print(json.dumps(sys.stdin.read()))"),
    "draft": $is_draft,
    "prerelease": $is_prerelease
}
EOF
)
    
    # Create the release
    local release_url="https://api.github.com/repos/${GITHUB_OWNER}/${PACKAGE_NAME}/releases"
    local release_response=$(curl -s -X POST \
        -H "Authorization: token $GITHUB_TOKEN" \
        -H "Content-Type: application/json" \
        -d "$release_json" \
        "$release_url")
    
    # Check if creation was successful
    local upload_url=$(echo "$release_response" | python3 -c "
import sys, json
try:
    data = json.load(sys.stdin)
    if 'upload_url' in data:
        print(data['upload_url'].split('{')[0])
    else:
        print('ERROR: ' + data.get('message', 'Unknown error'))
        sys.exit(1)
except json.JSONDecodeError as e:
    print('ERROR: Invalid JSON response')
    sys.exit(1)
" 2>/dev/null)
    
    if [[ "$upload_url" == ERROR:* ]]; then
        print_error "Failed to create release: ${upload_url#ERROR: }"
        exit 1
    fi
    
    print_success "Release created successfully!"
    
    # Get release URL for user
    local html_url=$(echo "$release_response" | python3 -c "
import sys, json
try:
    data = json.load(sys.stdin)
    print(data.get('html_url', ''))
except:
    pass
")
    
    echo "Release URL: $html_url"
    
    # Upload distribution files if available
    if find_distribution_files; then
        upload_release_assets "$upload_url"
    fi
}

# Function to upload release assets
upload_release_assets() {
    local upload_url="$1"
    
    print_step "Uploading release assets..."
    
    for file in "${DIST_FILES[@]}"; do
        local filename=$(basename "$file")
        local content_type="application/octet-stream"
        
        if [[ "$filename" == *.whl ]]; then
            content_type="application/zip"
        elif [[ "$filename" == *.tar.gz ]]; then
            content_type="application/gzip"
        fi
        
        print_step "Uploading $filename..."
        
        local upload_response=$(curl -s -X POST \
            -H "Authorization: token $GITHUB_TOKEN" \
            -H "Content-Type: $content_type" \
            --data-binary @"$file" \
            "${upload_url}?name=${filename}")
        
        local asset_url=$(echo "$upload_response" | python3 -c "
import sys, json
try:
    data = json.load(sys.stdin)
    if 'browser_download_url' in data:
        print('SUCCESS')
    else:
        print('ERROR: ' + data.get('message', 'Unknown error'))
except:
    print('ERROR: Invalid response')
" 2>/dev/null)
        
        if [[ "$asset_url" == ERROR:* ]]; then
            print_error "Failed to upload $filename: ${asset_url#ERROR: }"
        else
            print_success "Uploaded $filename successfully"
        fi
    done
}

# Function to show usage
show_usage() {
    echo "Usage: $0 [TAG] [OPTIONS]"
    echo ""
    echo "Creates a GitHub release for the package"
    echo ""
    echo "Arguments:"
    echo "  TAG                Release tag (default: v$VERSION)"
    echo ""
    echo "Options:"
    echo "  --draft           Create as draft release"
    echo "  --prerelease      Mark as pre-release"
    echo "  --help            Show this help message"
    echo ""
    echo "Examples:"
    echo "  $0                          # Create release v$VERSION"
    echo "  $0 v0.4.0                   # Create release v0.4.0"
    echo "  $0 v0.5.0-beta --prerelease # Create pre-release"
    echo "  $0 --draft                  # Create draft release"
    echo ""
    echo "Prerequisites:"
    echo "  - .env.local with GITHUB_TOKEN and GITHUB_OWNER"
    echo "  - Distribution files in $DIST_DIR/ (optional)"
    echo "  - Release notes in RELEASE_NOTES_v*.md (optional)"
}

# Main execution
main() {
    echo "=========================================================="
    echo "GitHub Release Creator for $PACKAGE_NAME"
    echo "=========================================================="
    echo ""
    
    # Parse arguments
    local tag="v$VERSION"
    local is_draft="false"
    local is_prerelease="false"
    
    while [[ $# -gt 0 ]]; do
        case $1 in
            --draft)
                is_draft="true"
                shift
                ;;
            --prerelease)
                is_prerelease="true"
                shift
                ;;
            --help)
                show_usage
                exit 0
                ;;
            -*)
                print_error "Unknown option: $1"
                show_usage
                exit 1
                ;;
            *)
                tag="$1"
                shift
                ;;
        esac
    done
    
    echo "Creating release: $tag"
    echo "Draft: $is_draft"
    echo "Pre-release: $is_prerelease"
    echo ""
    
    # Load tokens and verify setup
    load_env_tokens
    verify_repository
    
    # Check if release already exists
    if check_release_exists "$tag"; then
        echo ""
        read -p "Release already exists. Continue anyway? (y/N): " -n 1 -r
        echo
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then
            echo "Release creation cancelled."
            exit 0
        fi
    fi
    
    echo ""
    print_warning "This will create a GitHub release for $tag"
    read -p "Continue? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "Release creation cancelled."
        exit 0
    fi
    
    # Create the release
    create_github_release "$tag" "$is_draft" "$is_prerelease"
    
    echo ""
    print_success "✅ GitHub release created successfully!"
    echo ""
    echo "Next steps:"
    echo "1. Review the release on GitHub"
    echo "2. Edit release notes if needed"
    echo "3. Publish if created as draft"
    echo "4. Announce the release!"
}

# Run main function
main "$@"