# PyPI Upload Instructions for Itinerizer v0.5.0

## Current Status
✅ **Package is built and ready** - All files prepared
❌ **Not yet on PyPI** - Token authentication issue needs to be resolved

## Quick Fix Steps

### 1. Get a New PyPI Token
1. Go to https://pypi.org/manage/account/token/
2. Create a new API token with scope "Entire account" or project-specific
3. Copy the token (starts with `pypi-`)

### 2. Update Your Token
```bash
# Update the PYPI_TOKEN in .env.local
echo "PYPI_TOKEN=your-new-token-here" >> .env.local
```

### 3. Upload to PyPI
```bash
# Option A: Using the automated script
./publish.sh prod

# Option B: Direct upload
python -m twine upload --username __token__ --password YOUR_TOKEN_HERE dist/*
```

### 4. Verify Publication
```bash
# Check if it's available
pip search itinerizer
# Or try installing
pip install itinerizer
```

## Alternative: Use .pypirc Method

Create `~/.pypirc`:
```ini
[pypi]
username = __token__
password = your-token-here
```

Then upload:
```bash
python -m twine upload dist/*
```

## Files Ready for Upload
- `dist/itinerizer-0.5.0-py3-none-any.whl` (22KB)
- `dist/itinerizer-0.5.0.tar.gz` (28KB)

## After Successful Upload

Once published, users can install with:
```bash
pip install itinerizer              # Core library
pip install itinerizer[server]      # With FastAPI server
pip install itinerizer[web]         # With Flask web UI
pip install itinerizer[all]         # Everything
```

## Integration as a Library

Once on PyPI, other projects can use it:
```python
# In requirements.txt
itinerizer>=0.5.0

# In code
from itinerizer import ItineraryManager, Itinerary
```

## Need Help?
- PyPI documentation: https://pypi.org/help/
- API tokens: https://pypi.org/help/#apitoken
- Twine docs: https://twine.readthedocs.io/