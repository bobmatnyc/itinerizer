# Itinerizer Test Suite Documentation

## Overview

This comprehensive test suite provides full coverage for the Itinerizer travel itinerary management system, including unit tests, integration tests, and end-to-end scenarios.

## Test Structure

```
tests/
├── conftest.py           # Shared fixtures and configuration
├── requirements.txt      # Test dependencies
├── unit/                 # Unit tests for individual components
│   ├── test_itinerary_endpoints.py
│   ├── test_segment_endpoints.py
│   ├── test_traveler_endpoints.py
│   ├── test_analytics_validation.py
│   └── test_edge_cases.py
├── e2e/                  # End-to-end workflow tests
│   └── test_complete_workflows.py
└── factories/            # Test data factories
    └── test_data_factories.py
```

## Running Tests

### Quick Start

```bash
# Run all tests
./run_tests.sh

# Run only unit tests
./run_tests.sh --unit

# Run only E2E tests
./run_tests.sh --e2e

# Run tests in parallel
./run_tests.sh --parallel

# Run with verbose output
./run_tests.sh --verbose
```

### Using Pytest Directly

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/unit/test_itinerary_endpoints.py

# Run specific test class
pytest tests/unit/test_itinerary_endpoints.py::TestItineraryEndpoints

# Run specific test method
pytest tests/unit/test_itinerary_endpoints.py::TestItineraryEndpoints::test_create_itinerary_success

# Run tests by marker
pytest -m unit          # Unit tests only
pytest -m e2e           # E2E tests only
pytest -m segments      # Segment-related tests
pytest -m critical      # Critical functionality
```

### Coverage Reports

```bash
# Generate coverage report
pytest --cov=sample-code --cov-report=html

# View HTML coverage report
open htmlcov/index.html

# Set minimum coverage threshold
pytest --cov-fail-under=80
```

## Test Categories

### 1. Unit Tests

#### Itinerary Endpoints (`test_itinerary_endpoints.py`)
- **CRUD Operations**: Create, Read, Update, Delete itineraries
- **Validation**: Date ranges, status transitions, data types
- **Filtering**: Status, trip type, date ranges, pagination
- **Business Logic**: Version management, auto-updates

#### Segment Endpoints (`test_segment_endpoints.py`)
- **All Segment Types**: Flight, Hotel, Meeting, Activity, Transfer, Custom
- **CRUD Operations**: Add, retrieve, update, delete segments
- **Reordering**: Change segment order within itinerary
- **Validation**: Required fields, date/time conflicts, pricing

#### Traveler Endpoints (`test_traveler_endpoints.py`)
- **Traveler Management**: Add, update, remove travelers
- **Types**: Adult, Child, Infant, Senior
- **Loyalty Programs**: Add and manage loyalty information
- **Preferences**: Seat, meal, special assistance preferences
- **Validation**: Email, passport, age consistency

#### Analytics & Validation (`test_analytics_validation.py`)
- **Analytics**: Cost breakdowns, duration calculations, segment counts
- **Validation**: Complete itinerary validation, warning detection
- **Export**: JSON export functionality
- **Global Analytics**: Cross-itinerary summaries

#### Edge Cases (`test_edge_cases.py`)
- **Boundary Conditions**: Maximum items, extreme values
- **Special Characters**: Unicode, emojis, special symbols
- **Error Recovery**: Malformed requests, invalid data
- **Performance**: Large payloads, deep nesting, pagination

### 2. End-to-End Tests

#### Complete Workflows (`test_complete_workflows.py`)
- **Business Trip**: Full business travel workflow
- **Family Vacation**: Multi-traveler leisure trip
- **Multi-City Tour**: Complex itinerary with multiple destinations

## Test Fixtures

### Core Fixtures (in `conftest.py`)

- `isolated_manager`: Isolated ItineraryManager instance
- `client`: TestClient with isolated data
- `sample_itinerary_data`: Basic itinerary test data
- `sample_traveler_data`: Complete traveler with preferences
- `sample_flight_segment_data`: Flight segment with all fields
- `sample_hotel_segment_data`: Hotel reservation data
- `sample_meeting_segment_data`: Business meeting segment
- `sample_activity_segment_data`: Activity/tour segment
- `sample_transfer_segment_data`: Transfer/transportation segment
- `sample_custom_segment_data`: Custom segment with flexible fields
- `created_itinerary`: Pre-created itinerary
- `itinerary_with_traveler`: Itinerary with traveler added
- `itinerary_with_segments`: Itinerary with segments added
- `complete_itinerary`: Fully populated itinerary

## Test Data Factories

### Available Factories

#### ItineraryFactory
```python
# Create basic itinerary
itinerary = ItineraryFactory.create_basic()

# Create business trip
business_trip = ItineraryFactory.create_business_trip()

# Create invalid data for testing
invalid = ItineraryFactory.create_invalid()
```

#### TravelerFactory
```python
# Create different traveler types
adult = TravelerFactory.create_adult()
child = TravelerFactory.create_child(age=10)
infant = TravelerFactory.create_infant()
senior = TravelerFactory.create_senior()
```

#### SegmentFactory
```python
# Create various segment types
flight = SegmentFactory.create_flight()
hotel = SegmentFactory.create_hotel(nights=3)
meeting = SegmentFactory.create_meeting()
activity = SegmentFactory.create_activity()
transfer = SegmentFactory.create_transfer()
custom = SegmentFactory.create_custom()
```

#### ScenarioFactory
```python
# Create complex scenarios
overlapping = ScenarioFactory.create_overlapping_segments()
edge_prices = ScenarioFactory.create_edge_case_prices()
```

## Coverage Requirements

- **Minimum Coverage**: 80%
- **Target Coverage**: 90%+
- **Critical Paths**: 100%

### Coverage by Component

| Component | Target | Priority |
|-----------|--------|----------|
| API Endpoints | 95% | Critical |
| Validation Logic | 100% | Critical |
| Business Logic | 90% | High |
| Error Handling | 85% | High |
| Data Models | 80% | Medium |

## Testing Best Practices

### 1. Test Isolation
- Each test uses isolated data directory
- No shared state between tests
- Cleanup handled automatically

### 2. Test Data
- Use factories for consistent test data
- Avoid hardcoded values
- Generate realistic data

### 3. Assertions
- Use specific assertions
- Check both success and error cases
- Verify side effects

### 4. Performance
- Run tests in parallel when possible
- Use markers to organize tests
- Cache fixtures when appropriate

## Continuous Integration

### GitHub Actions Example

```yaml
name: Test Suite

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
        with:
          python-version: '3.9'
      - name: Install dependencies
        run: |
          pip install -r requirements.txt
          pip install -r tests/requirements.txt
      - name: Run tests
        run: ./run_tests.sh
      - name: Upload coverage
        uses: codecov/codecov-action@v2
```

## Troubleshooting

### Common Issues

1. **Import Errors**
   ```bash
   # Ensure sample-code is in path
   export PYTHONPATH=$PYTHONPATH:./sample-code
   ```

2. **Permission Errors**
   ```bash
   # Make test runner executable
   chmod +x run_tests.sh
   ```

3. **Dependency Issues**
   ```bash
   # Reinstall test dependencies
   pip install -r tests/requirements.txt --force-reinstall
   ```

4. **Slow Tests**
   ```bash
   # Run in parallel
   pytest -n auto
   ```

## Test Markers

Available pytest markers for organizing test runs:

- `@pytest.mark.unit` - Unit tests
- `@pytest.mark.e2e` - End-to-end tests
- `@pytest.mark.integration` - Integration tests
- `@pytest.mark.slow` - Slow running tests
- `@pytest.mark.smoke` - Quick validation tests
- `@pytest.mark.critical` - Critical functionality
- `@pytest.mark.segments` - Segment-specific tests
- `@pytest.mark.travelers` - Traveler-specific tests
- `@pytest.mark.analytics` - Analytics tests

## Adding New Tests

### 1. Create Test File
```python
# tests/unit/test_new_feature.py
import pytest
from fastapi.testclient import TestClient

class TestNewFeature:
    def test_feature_works(self, client: TestClient):
        response = client.get("/api/v1/new-feature")
        assert response.status_code == 200
```

### 2. Add Fixtures if Needed
```python
# tests/conftest.py
@pytest.fixture
def new_fixture():
    return {"test": "data"}
```

### 3. Use Factories for Test Data
```python
from tests.factories.test_data_factories import ItineraryFactory

def test_with_factory():
    data = ItineraryFactory.create_basic()
    # Use data in test
```

## Maintenance

### Regular Tasks

1. **Update Dependencies**: Monthly
   ```bash
   pip install --upgrade -r tests/requirements.txt
   ```

2. **Review Coverage**: Weekly
   ```bash
   pytest --cov-report=term-missing
   ```

3. **Clean Test Data**: As needed
   ```bash
   rm -rf /tmp/itinerizer_test_*
   ```

4. **Update Factories**: When models change
   - Ensure factories match current data models
   - Add new fields as needed

## Contact

For questions or issues with the test suite, please refer to the main project documentation or create an issue in the project repository.