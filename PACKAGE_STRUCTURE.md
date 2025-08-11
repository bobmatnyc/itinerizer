# Itinerizer v0.5.0 - PyPI Package Structure

## Overview

This document describes the complete PyPI package structure for Itinerizer v0.5.0, a comprehensive travel itinerary management system.

## Package Structure

```
itinerizer/
├── src/
│   └── itinerizer/                 # Main package
│       ├── __init__.py             # Package initialization and exports
│       ├── __version__.py          # Version information
│       ├── models.py               # Data models (Itinerary, Traveler, Segments, etc.)
│       ├── storage.py              # Storage implementations (JSONItineraryStore)
│       ├── validation.py           # Validation logic
│       ├── manager.py              # High-level API (ItineraryManager)
│       ├── cli.py                  # Command-line interface
│       ├── py.typed                # Type hints marker
│       └── server/                 # Optional FastAPI server
│           ├── __init__.py
│           ├── app.py              # FastAPI application
│           └── cli.py              # Server CLI
├── examples/
│   └── basic_usage.py              # Usage examples
├── LICENSE                         # MIT License
├── README.md                       # Comprehensive documentation
├── CHANGELOG.md                    # Version history
├── CONTRIBUTING.md                 # Contribution guidelines
├── AUTHORS                         # Contributors list
├── pyproject.toml                  # Modern Python packaging configuration
├── setup.py                        # Backwards compatibility
├── MANIFEST.in                     # Package inclusion rules
├── requirements.txt                # Core dependencies
├── requirements-dev.txt            # Development dependencies
├── build.sh                        # Build script
├── test_package.py                 # Package verification script
├── PACKAGE_STRUCTURE.md            # This file
└── .gitignore                      # Git ignore rules
```

## Key Features

### 1. **Core Library** (`src/itinerizer/`)
- **models.py**: Pydantic models for all data structures
- **storage.py**: Thread-safe JSON storage with singleton pattern
- **validation.py**: Business rule validation
- **manager.py**: High-level API for itinerary management

### 2. **Optional Components**
- **server/**: FastAPI REST API server (install with `pip install itinerizer[server]`)
- **Web UI**: Flask-based web interface (in `web_ui/` directory)

### 3. **Modular Design**
- Clean separation of concerns
- Type-safe with full type hints
- Extensible architecture
- Thread-safe operations

### 4. **Installation Options**

```bash
# Core library only
pip install itinerizer

# With REST API server
pip install itinerizer[server]

# With web interface
pip install itinerizer[web]

# With performance optimizations
pip install itinerizer[performance]

# Everything
pip install itinerizer[all]
```

## Package Configuration

### pyproject.toml
- Modern Python packaging using PEP 517/518
- Declares all dependencies and optional extras
- Configures build system and tools
- Includes metadata for PyPI

### MANIFEST.in
- Controls which files are included in the distribution
- Excludes unnecessary files (tests, docs, etc.)
- Includes essential files (LICENSE, README, etc.)

## Version Management

Version is centrally managed in `src/itinerizer/__version__.py`:
- Current version: 0.5.0
- Follows Semantic Versioning (SemVer)
- Updated in both `__version__.py` and `pyproject.toml`

## Building and Publishing

### Build the Package
```bash
./build.sh
```

### Test Locally
```bash
pip install dist/itinerizer-0.5.0-py3-none-any.whl
python test_package.py
```

### Upload to PyPI
```bash
# Test PyPI (for testing)
python -m twine upload --repository testpypi dist/*

# Production PyPI
python -m twine upload dist/*
```

## Development Workflow

1. **Setup Development Environment**
   ```bash
   python -m venv venv
   source venv/bin/activate
   pip install -e ".[dev]"
   ```

2. **Make Changes**
   - Follow coding standards (PEP 8, type hints)
   - Add tests for new features
   - Update documentation

3. **Run Tests**
   ```bash
   pytest
   pytest --cov=itinerizer
   ```

4. **Code Quality**
   ```bash
   black src/ tests/
   flake8 src/ tests/
   mypy src/
   ```

5. **Build and Test Package**
   ```bash
   ./build.sh
   pip install dist/*.whl
   python test_package.py
   ```

## API Structure

### Core Classes
- `ItineraryManager`: Main API for managing itineraries
- `Itinerary`: Main itinerary model
- `Traveler`: Traveler information
- `Segment`: Base class for travel segments
  - `FlightSegment`
  - `HotelSegment`
  - `MeetingSegment`
  - `ActivitySegment`
  - `TransferSegment`
  - `CustomSegment`

### Supporting Classes
- `Location`: Geographic locations
- `Company`: Service providers
- `Money`: Currency amounts
- `Address`: Physical addresses
- `LoyaltyProgram`: Loyalty program details
- `TravelPreferences`: User preferences

### Storage & Validation
- `JSONItineraryStore`: JSON file storage
- `ItineraryValidator`: Business rule validation
- `ValidationResult`: Validation results

## CLI Commands

### Main CLI (`itinerizer`)
```bash
itinerizer list [--status STATUS] [--trip-type TYPE]
itinerizer get ID [--json]
itinerizer create --file FILE.json
itinerizer delete ID
itinerizer validate FILE.json
itinerizer export ID --output FILE.json
```

### Server CLI (`itinerizer-server`)
```bash
itinerizer-server [--host HOST] [--port PORT] [--reload]
```

## Testing

The package includes comprehensive testing:
- Unit tests for models and validation
- Integration tests for storage
- End-to-end tests for the API
- Test coverage reporting

## Documentation

- **README.md**: Comprehensive user documentation
- **CHANGELOG.md**: Version history and changes
- **CONTRIBUTING.md**: Guidelines for contributors
- **API Docs**: Available at `/api/docs` when running the server
- **Examples**: Working examples in `examples/` directory

## License

MIT License - see LICENSE file for details

## Support

- GitHub Issues: Report bugs and request features
- Email: contact@itinerizer.io
- Documentation: https://itinerizer.readthedocs.io

---

## Summary

The Itinerizer v0.5.0 package provides:

✅ **Complete PyPI package structure** with modern Python packaging
✅ **Modular architecture** with clean separation of concerns
✅ **Type safety** with Pydantic models and type hints
✅ **Thread-safe storage** with file locking and caching
✅ **Optional components** for REST API and web UI
✅ **Comprehensive documentation** and examples
✅ **Professional tooling** for development and deployment
✅ **Extensible design** for custom segments and storage backends

The package is ready for:
- Local development and testing
- PyPI publication
- Production deployment
- Community contributions