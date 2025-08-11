# Streamlined PyPI Publication Guide

This guide documents the updated, streamlined publication process that uses tokens from your `.env.local` file automatically.

## Quick Start

The publication process is now fully automated using your existing tokens in `.env.local`:

```bash
# 1. Build the package
./build.sh

# 2. Test publish to PyPI Test instance
./publish.sh test

# 3. Publish to production PyPI
./publish.sh prod

# 4. Verify the publication
./verify_package.sh

# 5. Create GitHub release
./create_github_release.sh
```

## Token Configuration

Your `.env.local` file already contains the necessary tokens:

```bash
# Required for PyPI publication
PYPI_TOKEN=pypi-AgEIcHlwaS5vcmc...

# Required for GitHub releases
GITHUB_TOKEN=ghp_0MZB68hcrS9o...
GITHUB_OWNER=bobmatnyc
```

## Script Updates

### 1. Updated `publish.sh`

**New Features:**
- Automatically loads tokens from `.env.local`
- Creates temporary `.pypirc` configuration during publication
- Backs up and restores existing `.pypirc` files
- No manual `.pypirc` setup required
- Enhanced error handling and validation

**Usage:**
```bash
./publish.sh test   # Upload to Test PyPI
./publish.sh prod   # Upload to Production PyPI
```

### 2. Enhanced `verify_package.sh`

**New Features:**
- GitHub integration with repository verification
- Automatic release checking
- Suggests creating GitHub releases when missing
- Enhanced verification reporting
- Token-based authentication

**Usage:**
```bash
./verify_package.sh                    # Full verification
./verify_package.sh --skip-optional    # Skip optional deps
```

### 3. New `create_github_release.sh`

**Features:**
- Automated GitHub release creation
- Automatic distribution file upload
- Release notes from `RELEASE_NOTES_v*.md` or `CHANGELOG.md`
- Draft and pre-release support
- Repository verification

**Usage:**
```bash
./create_github_release.sh                          # Create v0.5.0 release
./create_github_release.sh v0.4.0                   # Create specific version
./create_github_release.sh --draft                  # Create draft release
./create_github_release.sh v0.5.0-beta --prerelease # Create pre-release
```

### 4. Updated `build.sh`

**New Features:**
- Integrated workflow guidance
- Clear next-steps instructions
- References to token-based scripts

## Complete Publication Workflow

### Step 1: Build Package
```bash
./build.sh
```

**What it does:**
- Cleans previous builds
- Updates build tools
- Creates wheel and source distributions
- Provides guidance for next steps

### Step 2: Test Publication (Recommended)
```bash
./publish.sh test
```

**What it does:**
- Loads tokens from `.env.local`
- Validates distribution files
- Runs twine check
- Sets up temporary PyPI authentication
- Uploads to Test PyPI
- Provides test installation instructions

### Step 3: Production Publication
```bash
./publish.sh prod
```

**What it does:**
- Same as test publication but uploads to production PyPI
- Requires explicit confirmation
- Cannot be undone - version numbers cannot be reused

### Step 4: Verify Publication
```bash
./verify_package.sh
```

**What it does:**
- Loads tokens from `.env.local`
- Checks PyPI availability
- Tests installation in clean environment
- Verifies imports and CLI functionality
- Tests optional dependencies
- Checks GitHub repository and releases
- Generates comprehensive verification report
- Suggests GitHub release if missing

### Step 5: Create GitHub Release
```bash
./create_github_release.sh
```

**What it does:**
- Loads GitHub tokens from `.env.local`
- Verifies repository access
- Checks if release already exists
- Creates release with auto-generated or custom notes
- Uploads distribution files as assets
- Provides release URL

## Security Features

### Token Security
- Tokens are loaded from `.env.local` (not committed to git)
- Temporary `.pypirc` files are automatically cleaned up
- Original configurations are backed up and restored
- No hardcoded credentials in scripts

### Error Handling
- Comprehensive validation before operations
- Automatic cleanup on script exit
- Clear error messages and troubleshooting guidance
- Safe defaults and confirmation prompts

## Troubleshooting

### Common Issues

**1. Token Loading Errors**
```bash
[ERROR] PYPI_TOKEN not found in .env.local
```
- Ensure `.env.local` exists in the project root
- Verify token variables are properly set
- Check for typos in variable names

**2. GitHub API Errors**
```bash
[ERROR] Repository not found or access denied (HTTP 404)
```
- Verify `GITHUB_OWNER` matches your username
- Ensure repository name matches package name
- Check GitHub token has appropriate permissions

**3. Distribution File Issues**
```bash
[ERROR] Distribution directory 'dist' not found!
```
- Run `./build.sh` first to create distribution files
- Ensure build completed successfully

### Debugging

Enable verbose output for troubleshooting:
```bash
set -x  # Add to script for detailed execution logging
```

View token loading (without exposing values):
```bash
./publish.sh test --help  # Will show if tokens load correctly
```

## Migration from Old Process

### What Changed
1. **No more manual `.pypirc` setup** - handled automatically
2. **GitHub integration added** - automatic release creation
3. **Enhanced verification** - more comprehensive testing
4. **Streamlined workflow** - fewer manual steps

### Old vs New Workflow

**Old Process:**
1. Manually configure `.pypirc` with tokens
2. Build package
3. Manually run twine upload commands
4. Manually verify on PyPI website
5. Manually create GitHub release
6. Manually upload distribution files

**New Process:**
1. Ensure `.env.local` has tokens (already done)
2. `./build.sh`
3. `./publish.sh test && ./publish.sh prod`
4. `./verify_package.sh`
5. `./create_github_release.sh`

## Best Practices

### Pre-Publication Checklist
- [ ] All tests pass
- [ ] Version number updated
- [ ] CHANGELOG.md updated
- [ ] Release notes prepared
- [ ] `.env.local` tokens valid

### Publication Order
1. Always test on Test PyPI first
2. Test installation from Test PyPI
3. Only publish to production PyPI when confident
4. Verify production publication immediately
5. Create GitHub release as final step

### Security Considerations
- Keep `.env.local` secure and never commit it
- Rotate tokens periodically
- Use minimal required token permissions
- Monitor publication logs for issues

## Support

If you encounter issues with the streamlined publication process:

1. Check this guide for troubleshooting steps
2. Review script output for specific error messages
3. Verify token configuration in `.env.local`
4. Test with dry runs when possible (use `--help` flags)

The scripts provide detailed logging and error messages to help identify and resolve issues quickly.