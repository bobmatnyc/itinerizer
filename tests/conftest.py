"""
Pytest configuration and shared fixtures for all tests.
"""

import os
import json
import tempfile
import shutil
from pathlib import Path
from datetime import datetime, date, timedelta
from decimal import Decimal
from uuid import uuid4
from typing import Generator, Dict, Any, Optional

import pytest
from fastapi.testclient import TestClient

# Import the FastAPI app
import sys
sys.path.insert(0, str(Path(__file__).parent.parent / "sample-code"))
import importlib.util
spec = importlib.util.spec_from_file_location("travel_api_server", Path(__file__).parent.parent / "sample-code" / "travel-api-server.py")
travel_api_server = importlib.util.module_from_spec(spec)
spec.loader.exec_module(travel_api_server)
app = travel_api_server.app
manager = travel_api_server.manager
from travel_itinerary import (
    ItineraryManager,
    Itinerary,
    ItineraryStatus,
    Traveler,
    TravelerType,
    SegmentType,
    SegmentStatus,
    FlightSegment,
    HotelSegment,
    MeetingSegment,
    ActivitySegment,
    TransferSegment,
    CustomSegment,
    Location,
    Company,
    Money,
    Address,
    LoyaltyProgram,
    TravelPreferences
)


@pytest.fixture(scope="session")
def test_data_dir() -> Path:
    """Create a temporary directory for test data that persists for the session."""
    temp_dir = Path(tempfile.mkdtemp(prefix="itinerizer_test_"))
    yield temp_dir
    # Cleanup after all tests
    shutil.rmtree(temp_dir, ignore_errors=True)


@pytest.fixture
def isolated_manager(test_data_dir: Path) -> Generator[ItineraryManager, None, None]:
    """Create an isolated ItineraryManager instance for each test."""
    # Create a unique subdirectory for this test
    test_dir = test_data_dir / str(uuid4())
    test_dir.mkdir(parents=True, exist_ok=True)
    
    # Create manager - current implementation doesn't support custom data dirs
    test_manager = ItineraryManager()
    
    yield test_manager
    
    # Cleanup is handled by test_data_dir fixture


@pytest.fixture
def client(isolated_manager: ItineraryManager) -> TestClient:
    """Create a test client with an isolated manager."""
    # Replace the global manager with our isolated one
    original_manager = travel_api_server.manager
    travel_api_server.manager = isolated_manager
    
    test_client = TestClient(app)
    
    yield test_client
    
    # Restore original manager
    travel_api_server.manager = original_manager


@pytest.fixture
def sample_itinerary_data() -> Dict[str, Any]:
    """Generate sample itinerary data for testing."""
    return {
        "title": "Test Business Trip to NYC",
        "description": "Quarterly business review meeting",
        "status": "DRAFT",
        "trip_type": "BUSINESS",
        "start_date": (date.today() + timedelta(days=30)).isoformat(),
        "end_date": (date.today() + timedelta(days=35)).isoformat(),
        "cost_center": "SALES-001",
        "project_code": "Q4-REVIEW",
        "tags": ["business", "quarterly-review", "nyc"],
        "travelers": [
            {
                "first_name": "John",
                "last_name": "Doe",
                "email": "john.doe@example.com",
                "phone": "+1-555-123-4567",
                "type": "ADULT",
                "date_of_birth": "1985-05-15",
                "passport_number": "A12345678",
                "passport_expiry": "2030-06-30",
                "passport_country": "US"
            }
        ],
        "metadata": {
            "purpose": "Q4 business review",
            "approval_status": "pending"
        }
    }


@pytest.fixture
def sample_traveler_data() -> Dict[str, Any]:
    """Generate sample traveler data for testing."""
    return {
        "first_name": "John",
        "last_name": "Doe",
        "email": "john.doe@example.com",
        "phone": "+1-555-123-4567",
        "type": "ADULT",
        "date_of_birth": "1985-05-15",
        "passport_number": "A12345678",
        "passport_expiry": "2030-06-30",
        "passport_country": "US",
        "loyalty_programs": [
            {
                "carrier": "AA",
                "number": "ABC123456",
                "tier": "Gold"
            },
            {
                "carrier": "Marriott",
                "number": "MAR789012",
                "tier": "Platinum"
            }
        ],
        "special_requests": ["Aisle seat preference", "Vegetarian meal"]
    }


@pytest.fixture
def sample_flight_segment_data() -> Dict[str, Any]:
    """Generate sample flight segment data for testing."""
    return {
        "segment_type": "FLIGHT",
        "status": "CONFIRMED",
        "start_datetime": (datetime.now() + timedelta(days=30)).isoformat(),
        "end_datetime": (datetime.now() + timedelta(days=30, hours=5)).isoformat(),
        "departure_location": {
            "airport_code": "JFK",
            "city": "New York",
            "country": "US",
            "terminal": "4",
            "gate": "B22"
        },
        "arrival_location": {
            "airport_code": "LAX",
            "city": "Los Angeles",
            "country": "US",
            "terminal": "2",
            "gate": "A15"
        },
        "airline": {
            "name": "American Airlines",
            "code": "AA"
        },
        "flight_number": "AA100",
        "confirmation_number": "ABC123",
        "fare_class": "Business",
        "seat_assignments": {
            "John Doe": "2A"
        },
        "baggage_allowance": "2 checked bags, 1 carry-on",
        "price": {
            "amount": "1250.00",
            "currency": "USD"
        },
        "metadata": {
            "booking_reference": "AA-REF-123",
            "ticket_number": "001-1234567890"
        }
    }


@pytest.fixture
def sample_hotel_segment_data() -> Dict[str, Any]:
    """Generate sample hotel segment data for testing."""
    return {
        "segment_type": "HOTEL",
        "status": "CONFIRMED",
        "check_in_date": (date.today() + timedelta(days=30)).isoformat(),
        "check_out_date": (date.today() + timedelta(days=33)).isoformat(),
        "check_in_time": "15:00",
        "check_out_time": "11:00",
        "property": {
            "name": "Marriott Marquis",
            "chain": "Marriott",
            "category": "5-star"
        },
        "location": {
            "address": {
                "street_1": "1535 Broadway",
                "city": "New York",
                "state": "NY",
                "postal_code": "10036",
                "country": "US"
            },
            "coordinates": {
                "latitude": 40.7589,
                "longitude": -73.9851
            }
        },
        "confirmation_number": "MAR456789",
        "room_type": "Deluxe King",
        "number_of_rooms": 1,
        "bed_configuration": "1 King",
        "board_basis": "Room Only",
        "cancellation_policy": "Free cancellation until 24 hours before check-in",
        "price": {
            "amount": "350.00",
            "currency": "USD"
        },
        "price_per_night": {
            "amount": "350.00",
            "currency": "USD"
        },
        "amenities": ["WiFi", "Gym", "Pool", "Business Center"],
        "special_requests": ["High floor", "Away from elevator"],
        "metadata": {
            "rate_code": "CORP001",
            "booking_source": "Direct"
        }
    }


@pytest.fixture
def sample_meeting_segment_data() -> Dict[str, Any]:
    """Generate sample meeting segment data for testing."""
    return {
        "segment_type": "MEETING",
        "status": "CONFIRMED",
        "start_datetime": (datetime.now() + timedelta(days=31, hours=9)).isoformat(),
        "end_datetime": (datetime.now() + timedelta(days=31, hours=17)).isoformat(),
        "title": "Q4 Business Review",
        "location": {
            "venue_name": "ABC Corporation HQ",
            "address": {
                "street_1": "100 Park Avenue",
                "street_2": "Floor 25",
                "city": "New York",
                "state": "NY",
                "postal_code": "10017",
                "country": "US"
            },
            "room": "Board Room A"
        },
        "organizer": {
            "name": "Jane Smith",
            "email": "jane.smith@abccorp.com",
            "phone": "+1-555-234-5678"
        },
        "attendees": [
            {
                "name": "John Doe",
                "email": "john.doe@example.com",
                "required": True
            },
            {
                "name": "Bob Johnson",
                "email": "bob.johnson@abccorp.com",
                "required": True
            }
        ],
        "agenda": "1. Q3 Review\n2. Q4 Planning\n3. Budget Discussion\n4. Strategic Initiatives",
        "meeting_url": "https://zoom.us/j/123456789",
        "dial_in_info": "+1-555-345-6789, Access Code: 123456",
        "materials_url": "https://drive.google.com/folder/abc123",
        "notes": "Prepare Q3 metrics presentation",
        "metadata": {
            "meeting_type": "quarterly_review",
            "department": "Sales"
        }
    }


@pytest.fixture
def sample_activity_segment_data() -> Dict[str, Any]:
    """Generate sample activity segment data for testing."""
    return {
        "segment_type": "ACTIVITY",
        "status": "CONFIRMED",
        "start_datetime": (datetime.now() + timedelta(days=32, hours=19)).isoformat(),
        "end_datetime": (datetime.now() + timedelta(days=32, hours=22)).isoformat(),
        "activity_name": "Broadway Show - Hamilton",
        "activity_type": "Entertainment",
        "location": {
            "venue_name": "Richard Rodgers Theatre",
            "address": {
                "street_1": "226 West 46th Street",
                "city": "New York",
                "state": "NY",
                "postal_code": "10036",
                "country": "US"
            }
        },
        "confirmation_number": "BRD789012",
        "voucher_number": "SHOW-2024-001",
        "provider": {
            "name": "Broadway Direct",
            "contact_phone": "+1-800-broadway"
        },
        "number_of_participants": 2,
        "price": {
            "amount": "350.00",
            "currency": "USD"
        },
        "price_per_person": {
            "amount": "175.00",
            "currency": "USD"
        },
        "inclusions": ["Orchestra seats", "Playbill"],
        "exclusions": ["Food and beverages"],
        "meeting_point": "Theatre entrance 30 minutes before showtime",
        "what_to_bring": ["Printed tickets", "Photo ID"],
        "cancellation_policy": "Non-refundable",
        "metadata": {
            "seat_numbers": "Orchestra Row J, Seats 101-102",
            "performance_date": "Evening performance"
        }
    }


@pytest.fixture
def sample_transfer_segment_data() -> Dict[str, Any]:
    """Generate sample transfer segment data for testing."""
    return {
        "segment_type": "TRANSFER",
        "status": "CONFIRMED",
        "start_datetime": (datetime.now() + timedelta(days=30, hours=8)).isoformat(),
        "end_datetime": (datetime.now() + timedelta(days=30, hours=9)).isoformat(),
        "transfer_type": "PRIVATE",
        "pickup_location": {
            "location_type": "HOTEL",
            "name": "Marriott Marquis",
            "address": {
                "street_1": "1535 Broadway",
                "city": "New York",
                "state": "NY",
                "postal_code": "10036",
                "country": "US"
            },
            "pickup_instructions": "Meet driver at main lobby"
        },
        "dropoff_location": {
            "location_type": "AIRPORT",
            "name": "JFK International Airport",
            "terminal": "Terminal 4",
            "address": {
                "city": "Queens",
                "state": "NY",
                "country": "US"
            }
        },
        "service_provider": {
            "name": "Elite Car Service",
            "contact_phone": "+1-555-456-7890",
            "contact_email": "dispatch@elitecar.com"
        },
        "vehicle_type": "Luxury Sedan",
        "driver_info": {
            "name": "TBD",
            "phone": "Will be provided 24 hours before"
        },
        "confirmation_number": "TRANS123456",
        "number_of_passengers": 1,
        "luggage_allowance": "2 large bags, 1 carry-on",
        "price": {
            "amount": "120.00",
            "currency": "USD"
        },
        "includes_gratuity": False,
        "cancellation_policy": "Free cancellation up to 4 hours before pickup",
        "special_instructions": "Flight is AA100 at 10:30 AM",
        "metadata": {
            "booking_platform": "Corporate Travel Portal",
            "cost_center": "SALES-001"
        }
    }


@pytest.fixture
def sample_custom_segment_data() -> Dict[str, Any]:
    """Generate sample custom segment data for testing."""
    return {
        "segment_type": "CUSTOM",
        "status": "TENTATIVE",
        "start_datetime": (datetime.now() + timedelta(days=33, hours=12)).isoformat(),
        "end_datetime": (datetime.now() + timedelta(days=33, hours=14)).isoformat(),
        "title": "Team Lunch",
        "description": "Informal team gathering and lunch",
        "location": {
            "name": "Joe's Restaurant",
            "address": {
                "street_1": "123 Main St",
                "city": "New York",
                "state": "NY",
                "postal_code": "10001",
                "country": "US"
            }
        },
        "category": "Dining",
        "confirmation_number": "LUNCH-001",
        "contact_info": {
            "name": "Joe's Restaurant",
            "phone": "+1-555-678-9012",
            "email": "reservations@joes.com"
        },
        "price": {
            "amount": "200.00",
            "currency": "USD"
        },
        "notes": "Reservation for 8 people",
        "custom_fields": {
            "reservation_name": "John Doe",
            "party_size": 8,
            "dietary_restrictions": ["Vegetarian options needed", "One gluten-free"],
            "occasion": "Team celebration"
        },
        "attachments": [],
        "metadata": {
            "expense_category": "team_building",
            "requires_receipt": True
        }
    }


@pytest.fixture
def created_itinerary_with_travelers(client: TestClient, sample_itinerary_data: Dict[str, Any]) -> Dict[str, Any]:
    """Create an itinerary with travelers and return its data."""
    response = client.post("/api/v1/itineraries", json=sample_itinerary_data)
    assert response.status_code == 201
    return response.json()["data"]


@pytest.fixture
def created_itinerary(client: TestClient, sample_itinerary_data: Dict[str, Any]) -> Dict[str, Any]:
    """Create an itinerary with one traveler for testing additional traveler operations."""
    # Create minimal itinerary data with one traveler for testing
    minimal_data = sample_itinerary_data.copy()
    # Keep only one traveler for testing additional ones
    minimal_data["travelers"] = [sample_itinerary_data["travelers"][0]]
    
    response = client.post("/api/v1/itineraries", json=minimal_data)
    assert response.status_code == 201
    return response.json()["data"]


@pytest.fixture
def itinerary_with_traveler(
    client: TestClient,
    created_itinerary: Dict[str, Any],
    sample_traveler_data: Dict[str, Any]
) -> Dict[str, Any]:
    """Create an itinerary with a traveler."""
    itinerary_id = created_itinerary["id"]
    response = client.post(
        f"/api/v1/itineraries/{itinerary_id}/travelers",
        json=sample_traveler_data
    )
    assert response.status_code == 201
    return created_itinerary


@pytest.fixture
def itinerary_with_segments(
    client: TestClient,
    created_itinerary: Dict[str, Any],
    sample_flight_segment_data: Dict[str, Any],
    sample_hotel_segment_data: Dict[str, Any]
) -> Dict[str, Any]:
    """Create an itinerary with multiple segments."""
    itinerary_id = created_itinerary["id"]
    
    # Add flight segment
    response = client.post(
        f"/api/v1/itineraries/{itinerary_id}/segments",
        json=sample_flight_segment_data
    )
    assert response.status_code == 201
    
    # Add hotel segment
    response = client.post(
        f"/api/v1/itineraries/{itinerary_id}/segments",
        json=sample_hotel_segment_data
    )
    assert response.status_code == 201
    
    return created_itinerary


@pytest.fixture
def complete_itinerary(
    client: TestClient,
    created_itinerary: Dict[str, Any],
    sample_traveler_data: Dict[str, Any],
    sample_flight_segment_data: Dict[str, Any],
    sample_hotel_segment_data: Dict[str, Any],
    sample_meeting_segment_data: Dict[str, Any],
    sample_activity_segment_data: Dict[str, Any],
    sample_transfer_segment_data: Dict[str, Any],
    sample_custom_segment_data: Dict[str, Any]
) -> Dict[str, Any]:
    """Create a complete itinerary with all segment types and travelers."""
    itinerary_id = created_itinerary["id"]
    
    # Add traveler
    response = client.post(
        f"/api/v1/itineraries/{itinerary_id}/travelers",
        json=sample_traveler_data
    )
    assert response.status_code == 201
    
    # Add all segment types
    segments = [
        sample_flight_segment_data,
        sample_hotel_segment_data,
        sample_meeting_segment_data,
        sample_activity_segment_data,
        sample_transfer_segment_data,
        sample_custom_segment_data
    ]
    
    for segment_data in segments:
        response = client.post(
            f"/api/v1/itineraries/{itinerary_id}/segments",
            json=segment_data
        )
        assert response.status_code == 201
    
    # Get the complete itinerary
    response = client.get(f"/api/v1/itineraries/{itinerary_id}")
    assert response.status_code == 200
    
    return response.json()["data"]