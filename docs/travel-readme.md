# Travel Itinerary Management System

A comprehensive Python-based travel itinerary management system with JSON storage, type safety, concurrent access protection, and a full-featured REST API for granular control over all itinerary components.

## Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Run the standalone example
python travel_itinerary.py

# Start the REST API server
python travel_api_server.py

# Run the complete API demo
python travel_api_demo.py
```

## REST API Quick Start

### 1. Start the API Server
```bash
python travel_api_server.py
# Server runs on http://localhost:[port]
```

### 2. Access Interactive Documentation
- **Swagger UI**: http://localhost:[port]/docs
- **ReDoc**: http://localhost:[port]/redoc

### 3. Use the Python Client
```python
from travel_api_client import APIClient
client = APIClient("http://localhost:[port]")

# List all itineraries
result = client.list_itineraries()

# Create, update, delete with full control
itinerary = client.create_itinerary(...)
client.add_segment(itinerary_id, segment)
client.reorder_segments(itinerary_id, strategy="chronological")
```

## Quick Usage

```python
from travel_itinerary import (
    ItineraryManager, Traveler, TravelerType,
    FlightSegment, HotelSegment, MeetingSegment,
    Location, Company, Money
)
from datetime import date, datetime
from decimal import Decimal

# Initialize the manager
manager = ItineraryManager()

# Create a traveler
traveler = Traveler(
    type=TravelerType.ADULT,
    first_name="John",
    last_name="Doe",
    email="john@example.com"
)

# Create an itinerary
itinerary = manager.create_itinerary(
    title="Paris Vacation",
    start_date=date(2025, 6, 1),
    end_date=date(2025, 6, 7),
    travelers=[traveler],
    trip_type="LEISURE"
)

# Add a flight
flight = FlightSegment(
    flight_number="AF123",
    airline=Company(name="Air France", code="AF"),
    origin=Location(name="New York JFK", code="JFK"),
    destination=Location(name="Paris CDG", code="CDG"),
    departure_datetime=datetime(2025, 6, 1, 21, 0),
    arrival_datetime=datetime(2025, 6, 2, 10, 30),
    traveler_ids=[traveler.id],
    cabin="ECONOMY",
    confirmation_number="XYZ789"
)
manager.add_segment(itinerary.id, flight)

# Retrieve and display
loaded = manager.get_itinerary(itinerary.id)
print(f"Itinerary: {loaded.title}")
print(f"Segments: {len(loaded.segments)}")
```

## Storage Structure

Itineraries are stored as JSON files in:
```
data/
├── itineraries/     # Main storage
│   └── {uuid}.json  # One file per itinerary
└── backups/         # Automatic backups on edit
    └── {uuid}_{timestamp}.json
```

## API Features

### Complete REST API with Granular Control

#### Itinerary Operations
- **List all** with filtering, pagination, and sorting
- **Create** new itineraries with validation
- **Get** full or partial details with field selection
- **Update** entire itinerary (PUT) or specific fields (PATCH)
- **Delete** with cascade protection
- **Export** in multiple formats (JSON, summary, timeline)

#### Segment Management (Flights, Hotels, Meetings, Activities, etc.)
- **List** segments with type and date filtering
- **Add** any segment type to existing itineraries
- **Get** individual segment details
- **Update** full segment or patch specific fields
- **Delete** segments with validation
- **Reorder** manually or chronologically

#### Traveler Management
- **List** all travelers in an itinerary
- **Add** new travelers with loyalty programs
- **Get** individual traveler details
- **Update** traveler information
- **Remove** travelers (with referential integrity check)

#### Analytics & Validation
- **Itinerary analytics**: Duration, costs, completion percentage
- **System analytics**: Total itineraries, status breakdown
- **Validation**: Check business rules without saving
- **Health checks**: API status monitoring

### API Endpoints Summary
```
GET    /api/v1/itineraries                    # List all
POST   /api/v1/itineraries                    # Create new
GET    /api/v1/itineraries/{id}               # Get specific
PUT    /api/v1/itineraries/{id}               # Replace
PATCH  /api/v1/itineraries/{id}               # Partial update
DELETE /api/v1/itineraries/{id}               # Delete

GET    /api/v1/itineraries/{id}/segments      # List segments
POST   /api/v1/itineraries/{id}/segments      # Add segment
GET    /api/v1/itineraries/{id}/segments/{sid}# Get segment
PUT    /api/v1/itineraries/{id}/segments/{sid}# Update segment
PATCH  /api/v1/itineraries/{id}/segments/{sid}# Patch segment
DELETE /api/v1/itineraries/{id}/segments/{sid}# Delete segment
POST   /api/v1/itineraries/{id}/segments/reorder # Reorder

GET    /api/v1/itineraries/{id}/travelers     # List travelers
POST   /api/v1/itineraries/{id}/travelers     # Add traveler
GET    /api/v1/itineraries/{id}/travelers/{tid}# Get traveler
PATCH  /api/v1/itineraries/{id}/travelers/{tid}# Update traveler
DELETE /api/v1/itineraries/{id}/travelers/{tid}# Remove traveler

GET    /api/v1/itineraries/{id}/analytics     # Itinerary stats
GET    /api/v1/analytics/summary              # System stats
POST   /api/v1/validate                       # Validate without saving
GET    /api/v1/itineraries/{id}/export        # Export formats
```

### Segments
- **FlightSegment**: Airlines, flight numbers, departure/arrival
- **HotelSegment**: Properties, check-in/out dates, room details
- **MeetingSegment**: Business meetings with agenda and attendees
- **ActivitySegment**: Tours, attractions, events
- **TransferSegment**: Ground transportation
- **CustomSegment**: Anything else with custom data

### Features
- **Thread-Safe**: Singleton pattern prevents concurrent write conflicts
- **Versioning**: Optimistic locking with version numbers
- **Validation**: Business rules and chronological validation
- **Caching**: 5-minute cache for read performance
- **Type Safety**: Full Pydantic validation and type hints
- **Extensible**: Custom metadata fields throughout

## Advanced Usage

### Batch Operations
```python
# Load existing itinerary
itinerary = manager.get_itinerary(itinerary_id)

# Add multiple segments
itinerary.segments.extend([segment1, segment2, segment3])

# Sort by time
itinerary.segments.sort(key=lambda s: s.start_datetime)

# Update with validation
manager.update_itinerary(itinerary)
```

### Search and List
```python
# List all itineraries
all_ids = manager.list_itineraries()

# Load each and filter (future: add search method)
for itin_id in all_ids:
    itin = manager.get_itinerary(itin_id)
    if itin.trip_type == "BUSINESS":
        print(f"Business trip: {itin.title}")
```

### Custom Segments
```python
from travel_itinerary import CustomSegment

custom = CustomSegment(
    title="Wine Tasting",
    description="Bordeaux vineyard tour",
    location=Location(name="Château Margaux", country="FR"),
    start_datetime=datetime(2025, 6, 3, 14, 0),
    end_datetime=datetime(2025, 6, 3, 17, 0),
    traveler_ids=[traveler.id],
    custom_type="TOUR",
    custom_data={
        "guide": "Pierre",
        "includes": ["tasting", "tour", "lunch"],
        "wines": 6
    }
)
```

## Type Checking

```bash
# Run mypy for type checking
mypy travel_itinerary.py --strict
```

## Thread Safety

The singleton pattern ensures safe concurrent access:

```python
import threading

def update_task(manager, itin_id):
    # Safe concurrent updates
    itin = manager.get_itinerary(itin_id)
    # ... modifications ...
    manager.update_itinerary(itin)

# Multiple threads can safely read/write
threads = [
    threading.Thread(target=update_task, args=(manager, itin_id))
    for _ in range(10)
]
```

## Data Model

### Core Structure
```
Itinerary
├── id: UUID
├── title: str
├── status: DRAFT|PLANNED|CONFIRMED|IN_PROGRESS|COMPLETED|CANCELLED
├── dates: start_date, end_date
├── travelers: List[Traveler]
│   ├── id: UUID
│   ├── name: first, last
│   ├── email: str
│   └── loyalty_programs: List[LoyaltyProgram]
└── segments: List[Segment]
    ├── id: UUID
    ├── type: FLIGHT|HOTEL|MEETING|etc
    ├── status: TENTATIVE|CONFIRMED|etc
    ├── datetime: start, end
    └── [type-specific fields]
```

## Future Enhancements

- **SQLite Migration**: Use `--use-sqlite` flag (coming soon)
- **REST API**: FastAPI server with OpenAPI docs
- **Export**: PDF, ICS calendar, mobile passes
- **Search**: Full-text search across itineraries
- **NDC Integration**: Direct airline connectivity

## License

MIT License - See LICENSE file for details