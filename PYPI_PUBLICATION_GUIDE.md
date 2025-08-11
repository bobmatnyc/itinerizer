# PyPI Publication Guide for Itinerizer v0.5.0

This comprehensive guide covers the complete process of publishing the Itinerizer package to PyPI, from setup to verification.

## 📋 Prerequisites

### Required Tools
- [x] Python 3.8+ installed
- [x] `pip` and `setuptools` up to date
- [x] `twine` for uploading packages: `pip install twine`
- [x] `build` for creating distributions: `pip install build`

### Accounts and Tokens
- [x] PyPI account: https://pypi.org/account/register/
- [x] Test PyPI account: https://test.pypi.org/account/register/
- [x] API tokens generated for both accounts

### Package Preparation
- [x] Package built and tested (`dist/` directory with `.whl` and `.tar.gz`)
- [x] QA approval received
- [x] All tests passing
- [x] Version number finalized (0.5.0)

## 🚀 Step-by-Step Publication Process

### Step 1: Configure API Tokens

1. **Generate API Tokens**:
   - PyPI: https://pypi.org/manage/account/token/
   - Test PyPI: https://test.pypi.org/manage/account/token/

2. **Set up .pypirc file**:
   ```bash
   # Copy template and edit with your tokens
   cp .pypirc.template ~/.pypirc
   chmod 600 ~/.pypirc
   
   # Edit ~/.pypirc and replace <your-*-api-token> with actual tokens
   nano ~/.pypirc
   ```

3. **Verify configuration**:
   ```bash
   # Check file exists and has correct permissions
   ls -la ~/.pypirc
   # Should show: -rw------- 1 user user ... .pypirc
   ```

### Step 2: Pre-Publication Validation

1. **Validate distributions**:
   ```bash
   # Check that distribution files exist
   ls -la dist/
   # Should show:
   # itinerizer-0.5.0-py3-none-any.whl (22KB)
   # itinerizer-0.5.0.tar.gz (28KB)
   ```

2. **Run twine check**:
   ```bash
   twine check dist/itinerizer-0.5.0*
   ```

3. **Verify package metadata**:
   ```bash
   # Extract and inspect metadata
   python -m zipfile -l dist/itinerizer-0.5.0-py3-none-any.whl
   tar -tzf dist/itinerizer-0.5.0.tar.gz | head -20
   ```

### Step 3: Test Publication (Recommended)

**Always test on Test PyPI first!**

1. **Upload to Test PyPI**:
   ```bash
   ./publish.sh test
   ```
   
   Or manually:
   ```bash
   twine upload --repository testpypi dist/itinerizer-0.5.0*
   ```

2. **Test installation from Test PyPI**:
   ```bash
   # Create test environment
   python -m venv test_env
   source test_env/bin/activate
   
   # Install from Test PyPI
   pip install --index-url https://test.pypi.org/simple/ \
               --extra-index-url https://pypi.org/simple/ \
               itinerizer==0.5.0
   
   # Test basic functionality
   python -c "import itinerizer; print(itinerizer.__version__)"
   itinerizer --help
   
   # Cleanup
   deactivate
   rm -rf test_env
   ```

3. **Verify Test PyPI page**:
   - Visit: https://test.pypi.org/project/itinerizer/0.5.0/
   - Check package description, metadata, and files

### Step 4: Production Publication

**⚠️ Warning: This action cannot be undone!**

1. **Final checks**:
   ```bash
   # Verify all tests pass
   python -m pytest tests/ -v
   
   # Verify build is clean
   rm -rf dist/ build/ *.egg-info/
   python -m build
   ```

2. **Upload to Production PyPI**:
   ```bash
   ./publish.sh prod
   ```
   
   Or manually:
   ```bash
   twine upload --repository pypi dist/itinerizer-0.5.0*
   ```

3. **Confirm upload**:
   - You'll see upload progress
   - Wait for "Successfully uploaded..." message
   - Note any warnings or errors

### Step 5: Post-Publication Verification

1. **Run automated verification**:
   ```bash
   ./verify_package.sh
   ```

2. **Manual verification steps**:
   ```bash
   # Wait a few minutes for PyPI to process
   # Create clean environment
   python -m venv verify_env
   source verify_env/bin/activate
   
   # Install from PyPI
   pip install itinerizer==0.5.0
   
   # Test installation
   python -c "
   import itinerizer
   print(f'Version: {itinerizer.__version__}')
   print('Installation successful!')
   "
   
   # Test CLI
   itinerizer --version
   itinerizer --help
   
   # Cleanup
   deactivate
   rm -rf verify_env
   ```

3. **Check PyPI page**:
   - Visit: https://pypi.org/project/itinerizer/0.5.0/
   - Verify description, metadata, and download links

## 🏷️ GitHub Release Creation

### Step 1: Create Git Tag

```bash
# Create annotated tag
git tag -a v0.5.0 -m "Release version 0.5.0"

# Push tag to origin
git push origin v0.5.0
```

### Step 2: Create GitHub Release

1. **Go to GitHub repository**
2. **Navigate to "Releases" → "Create a new release"**
3. **Fill in release details**:
   - **Tag version**: `v0.5.0`
   - **Release title**: `Itinerizer v0.5.0 - Complete PyPI Package with Modular Architecture`
   - **Description**: Copy content from `RELEASE_NOTES_v0.5.0.md`
   - **Attach files**: Upload `dist/itinerizer-0.5.0.tar.gz` and `dist/itinerizer-0.5.0-py3-none-any.whl`

4. **Publish release**

### Step 3: Update Repository

1. **Add PyPI badges to README.md**:
   ```markdown
   ![PyPI](https://img.shields.io/pypi/v/itinerizer)
   ![Python Support](https://img.shields.io/pypi/pyversions/itinerizer)
   ![Downloads](https://img.shields.io/pypi/dm/itinerizer)
   ![License](https://img.shields.io/pypi/l/itinerizer)
   ```

2. **Update installation instructions**:
   ```markdown
   ## Installation
   
   ```bash
   pip install itinerizer
   ```
   ```

3. **Commit and push changes**:
   ```bash
   git add README.md
   git commit -m "Update README with PyPI publication info"
   git push origin main
   ```

## 📊 Monitoring and Analytics

### PyPI Analytics
- **Downloads**: Monitor at https://pypistats.org/packages/itinerizer
- **Package stats**: Check PyPI project page
- **User feedback**: Monitor GitHub issues

### Health Checks
- **Weekly**: Check package installation
- **Monthly**: Verify all optional dependencies
- **Per release**: Run full verification suite

## 🔧 Troubleshooting

### Common Issues

#### Upload Fails with 403 Forbidden
- **Cause**: Invalid API token or insufficient permissions
- **Solution**: 
  1. Regenerate API token on PyPI
  2. Update ~/.pypirc with new token
  3. Ensure token has upload permissions

#### Package Already Exists Error
- **Cause**: Version 0.5.0 already published
- **Solution**: 
  1. Cannot republish same version
  2. Must increment version number
  3. Delete local dist files and rebuild

#### Twine Check Fails
- **Cause**: Metadata or distribution issues
- **Solution**:
  1. Check pyproject.toml for errors
  2. Rebuild distributions: `rm -rf dist/ && python -m build`
  3. Review error messages and fix issues

#### Import Errors After Installation
- **Cause**: Missing dependencies or installation issues
- **Solution**:
  1. Check dependency specifications in pyproject.toml
  2. Test in clean virtual environment
  3. Verify package contents in distribution

### Getting Help

1. **Check documentation**: https://itinerizer.readthedocs.io
2. **Search issues**: https://github.com/yourusername/itinerizer/issues
3. **Create new issue**: Include error messages and steps to reproduce
4. **PyPI support**: https://pypi.org/help/

## ✅ Post-Publication Checklist

- [ ] Package successfully uploaded to PyPI
- [ ] Installation verified in clean environment
- [ ] CLI commands working
- [ ] Optional dependencies installable
- [ ] GitHub release created with tag v0.5.0
- [ ] README updated with PyPI badges
- [ ] Documentation updated with installation instructions
- [ ] Team notified of successful release
- [ ] Release announced on relevant channels
- [ ] Monitoring set up for download stats
- [ ] Next version planning initiated

## 🔄 Future Release Process

For subsequent releases, follow this same process but:

1. **Update version** in `pyproject.toml` and `src/itinerizer/__version__.py`
2. **Update CHANGELOG.md** with new version details
3. **Run full test suite** to ensure quality
4. **Follow this guide** for consistent release process

## 📚 Additional Resources

- **Python Packaging Guide**: https://packaging.python.org/
- **twine documentation**: https://twine.readthedocs.io/
- **PyPI Help**: https://pypi.org/help/
- **Test PyPI**: https://test.pypi.org/
- **Semantic Versioning**: https://semver.org/

---

**Generated for Itinerizer v0.5.0**  
**Last updated**: January 11, 2025

For questions or issues with this guide, please create an issue in the GitHub repository.