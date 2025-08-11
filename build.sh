#!/bin/bash
#
# Build script for Itinerizer PyPI package
#

set -e

echo "========================================="
echo "Building Itinerizer Package"
echo "========================================="

# Clean previous builds
echo "Cleaning previous builds..."
rm -rf build dist src/*.egg-info

# Ensure we have the latest build tools
echo "Ensuring build tools are up to date..."
pip install --upgrade pip setuptools wheel build twine

# Build the package
echo "Building package..."
python -m build

# Show the built files
echo ""
echo "Built packages:"
ls -la dist/

echo ""
echo "========================================="
echo "Build Complete!"
echo "========================================="
echo ""
echo "Next steps:"
echo ""
echo "1. Test the package locally:"
echo "   pip install dist/itinerizer-0.5.0-py3-none-any.whl"
echo ""
echo "2. Publish to PyPI using the integrated publication system:"
echo "   ./publish.sh test    # Upload to Test PyPI first"
echo "   ./publish.sh prod    # Upload to Production PyPI"
echo ""
echo "3. Verify the publication:"
echo "   ./verify_package.sh"
echo ""
echo "4. Create GitHub release:"
echo "   ./create_github_release.sh"
echo ""
echo "All scripts will use tokens from .env.local automatically!"
echo ""