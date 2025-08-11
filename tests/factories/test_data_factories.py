"""
Test data factories for generating various test scenarios.
"""

import random
import string
from datetime import date, datetime, timedelta
from decimal import Decimal
from typing import Dict, Any, Optional, List
from uuid import uuid4


class ItineraryFactory:
    """Factory for generating itinerary test data."""
    
    @staticmethod
    def create_basic(
        title: Optional[str] = None,
        status: str = "DRAFT",
        trip_type: str = "LEISURE",
        days_from_now: int = 30,
        duration_days: int = 5
    ) -> Dict[str, Any]:
        """Create basic itinerary data."""
        start_date = date.today() + timedelta(days=days_from_now)
        end_date = start_date + timedelta(days=duration_days)
        
        return {
            "title": title or f"Test Trip {uuid4().hex[:8]}",
            "description": "Auto-generated test itinerary",
            "status": status,
            "trip_type": trip_type,
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
            "tags": ["test", "auto-generated"],
            "metadata": {"test": True}
        }
    
    @staticmethod
    def create_business_trip() -> Dict[str, Any]:
        """Create business trip itinerary."""
        return {
            "title": f"Business Trip - {random.choice(['NYC', 'SF', 'LA', 'CHI'])}",
            "description": "Quarterly business review",
            "status": "PLANNED",
            "trip_type": "BUSINESS",
            "start_date": (date.today() + timedelta(days=14)).isoformat(),
            "end_date": (date.today() + timedelta(days=17)).isoformat(),
            "cost_center": f"DEPT-{random.randint(100, 999)}",
            "project_code": f"PROJ-{random.randint(1000, 9999)}",
            "tags": ["business", "meeting", "quarterly-review"],
            "metadata": {
                "purpose": "Business meeting",
                "requires_approval": True,
                "budget": 5000
            }
        }
    
    @staticmethod
    def create_invalid() -> Dict[str, Any]:
        """Create invalid itinerary data for testing validation."""
        return {
            "title": "",  # Empty title
            "status": "INVALID_STATUS",
            "trip_type": "INVALID_TYPE",
            "start_date": (date.today() + timedelta(days=10)).isoformat(),
            "end_date": (date.today() + timedelta(days=5)).isoformat(),  # End before start
        }


class TravelerFactory:
    """Factory for generating traveler test data."""
    
    @staticmethod
    def create_adult(
        first_name: Optional[str] = None,
        last_name: Optional[str] = None,
        email: Optional[str] = None
    ) -> Dict[str, Any]:
        """Create adult traveler data."""
        fname = first_name or random.choice(["John", "Jane", "Bob", "Alice", "Charlie", "Diana"])
        lname = last_name or random.choice(["Smith", "Johnson", "Williams", "Brown", "Jones"])
        
        return {
            "first_name": fname,
            "last_name": lname,
            "email": email or f"{fname.lower()}.{lname.lower()}@example.com",
            "phone": f"+1-555-{random.randint(100, 999)}-{random.randint(1000, 9999)}",
            "type": "ADULT",
            "date_of_birth": (date.today() - timedelta(days=365*random.randint(25, 65))).isoformat(),
            "passport_number": f"{''.join(random.choices(string.ascii_uppercase, k=2))}{random.randint(1000000, 9999999)}",
            "passport_expiry": (date.today() + timedelta(days=365*random.randint(1, 10))).isoformat(),
            "passport_country": random.choice(["US", "UK", "CA", "AU", "DE", "FR"]),
            "loyalty_programs": [
                {
                    "airline": random.choice(["AA", "DL", "UA", "BA"]),
                    "number": f"{''.join(random.choices(string.ascii_uppercase + string.digits, k=10))}",
                    "status": random.choice(["Silver", "Gold", "Platinum"])
                }
            ],
            "preferences": {
                "seat_preference": random.choice(["AISLE", "WINDOW", "MIDDLE"]),
                "meal_preference": random.choice(["REGULAR", "VEGETARIAN", "VEGAN", "KOSHER"]),
                "special_assistance": []
            }
        }
    
    @staticmethod
    def create_child(age: int = 10) -> Dict[str, Any]:
        """Create child traveler data."""
        return {
            "first_name": random.choice(["Tommy", "Lucy", "Billy", "Emma"]),
            "last_name": random.choice(["Smith", "Johnson", "Williams"]),
            "email": f"child{random.randint(1, 999)}@example.com",
            "type": "CHILD",
            "date_of_birth": (date.today() - timedelta(days=365*age)).isoformat()
        }
    
    @staticmethod
    def create_infant() -> Dict[str, Any]:
        """Create infant traveler data."""
        return {
            "first_name": random.choice(["Baby", "Little"]),
            "last_name": random.choice(["Smith", "Johnson"]),
            "email": f"infant{random.randint(1, 999)}@example.com",
            "type": "INFANT",
            "date_of_birth": (date.today() - timedelta(days=random.randint(30, 365))).isoformat()
        }
    
    @staticmethod
    def create_senior() -> Dict[str, Any]:
        """Create senior traveler data."""
        return {
            "first_name": random.choice(["George", "Margaret", "Robert", "Elizabeth"]),
            "last_name": random.choice(["Anderson", "Thompson", "Davis"]),
            "email": f"senior{random.randint(1, 999)}@example.com",
            "phone": f"+1-555-{random.randint(100, 999)}-{random.randint(1000, 9999)}",
            "type": "SENIOR",
            "date_of_birth": (date.today() - timedelta(days=365*random.randint(65, 85))).isoformat(),
            "preferences": {
                "seat_preference": "AISLE",
                "special_assistance": ["Wheelchair assistance"]
            }
        }
    
    @staticmethod
    def create_invalid() -> Dict[str, Any]:
        """Create invalid traveler data for testing validation."""
        return {
            "first_name": "",  # Empty name
            "last_name": "Test",
            "email": "invalid-email",  # Invalid email format
            "type": "INVALID_TYPE",
            "date_of_birth": (date.today() + timedelta(days=1)).isoformat()  # Future date
        }


class SegmentFactory:
    """Factory for generating segment test data."""
    
    @staticmethod
    def create_flight(
        days_from_now: int = 30,
        duration_hours: int = 5,
        departure_code: str = "JFK",
        arrival_code: str = "LAX"
    ) -> Dict[str, Any]:
        """Create flight segment data."""
        start_time = datetime.now() + timedelta(days=days_from_now)
        end_time = start_time + timedelta(hours=duration_hours)
        
        airlines = [
            {"name": "American Airlines", "code": "AA"},
            {"name": "Delta", "code": "DL"},
            {"name": "United", "code": "UA"},
            {"name": "Southwest", "code": "WN"}
        ]
        
        airline = random.choice(airlines)
        
        return {
            "segment_type": "FLIGHT",
            "status": random.choice(["CONFIRMED", "TENTATIVE", "WAITLISTED"]),
            "start_datetime": start_time.isoformat(),
            "end_datetime": end_time.isoformat(),
            "departure_location": {
                "airport_code": departure_code,
                "city": "New York",
                "country": "US",
                "terminal": str(random.randint(1, 8)),
                "gate": f"{random.choice(['A', 'B', 'C', 'D'])}{random.randint(1, 50)}"
            },
            "arrival_location": {
                "airport_code": arrival_code,
                "city": "Los Angeles",
                "country": "US",
                "terminal": str(random.randint(1, 8)),
                "gate": f"{random.choice(['A', 'B', 'C', 'D'])}{random.randint(1, 50)}"
            },
            "airline": airline,
            "flight_number": f"{airline['code']}{random.randint(100, 9999)}",
            "confirmation_number": ''.join(random.choices(string.ascii_uppercase + string.digits, k=6)),
            "fare_class": random.choice(["Economy", "Premium Economy", "Business", "First"]),
            "seat_assignments": {},
            "baggage_allowance": "2 checked bags, 1 carry-on",
            "price": {
                "amount": str(random.randint(200, 2000)),
                "currency": "USD"
            }
        }
    
    @staticmethod
    def create_hotel(
        check_in_days_from_now: int = 30,
        nights: int = 3
    ) -> Dict[str, Any]:
        """Create hotel segment data."""
        check_in = date.today() + timedelta(days=check_in_days_from_now)
        check_out = check_in + timedelta(days=nights)
        
        hotels = [
            {"name": "Marriott Marquis", "chain": "Marriott"},
            {"name": "Hilton Garden Inn", "chain": "Hilton"},
            {"name": "Hyatt Regency", "chain": "Hyatt"},
            {"name": "Sheraton", "chain": "Sheraton"}
        ]
        
        hotel = random.choice(hotels)
        
        return {
            "segment_type": "HOTEL",
            "status": "CONFIRMED",
            "check_in_date": check_in.isoformat(),
            "check_out_date": check_out.isoformat(),
            "check_in_time": "15:00",
            "check_out_time": "11:00",
            "property": {
                **hotel,
                "category": random.choice(["3-star", "4-star", "5-star"])
            },
            "location": {
                "address": {
                    "street_1": f"{random.randint(100, 9999)} Main Street",
                    "city": random.choice(["New York", "Los Angeles", "Chicago", "Miami"]),
                    "state": random.choice(["NY", "CA", "IL", "FL"]),
                    "postal_code": f"{random.randint(10000, 99999)}",
                    "country": "US"
                }
            },
            "confirmation_number": ''.join(random.choices(string.ascii_uppercase + string.digits, k=8)),
            "room_type": random.choice(["Standard", "Deluxe", "Suite", "Executive"]),
            "number_of_rooms": 1,
            "bed_configuration": random.choice(["1 King", "2 Queens", "1 Queen"]),
            "board_basis": random.choice(["Room Only", "Breakfast Included", "Half Board"]),
            "cancellation_policy": "Free cancellation until 24 hours before check-in",
            "price": {
                "amount": str(random.randint(100, 500)),
                "currency": "USD"
            },
            "price_per_night": {
                "amount": str(random.randint(100, 500)),
                "currency": "USD"
            },
            "amenities": ["WiFi", "Gym", "Pool"],
            "special_requests": []
        }
    
    @staticmethod
    def create_meeting(days_from_now: int = 31) -> Dict[str, Any]:
        """Create meeting segment data."""
        start_time = datetime.now() + timedelta(days=days_from_now, hours=9)
        end_time = start_time + timedelta(hours=random.randint(1, 8))
        
        return {
            "segment_type": "MEETING",
            "status": "CONFIRMED",
            "start_datetime": start_time.isoformat(),
            "end_datetime": end_time.isoformat(),
            "title": random.choice(["Quarterly Review", "Project Kickoff", "Client Meeting", "Team Sync"]),
            "location": {
                "venue_name": f"{random.choice(['ABC', 'XYZ', 'Tech', 'Global'])} Corporation",
                "address": {
                    "street_1": f"{random.randint(100, 999)} Business Blvd",
                    "street_2": f"Floor {random.randint(1, 50)}",
                    "city": random.choice(["New York", "San Francisco", "Seattle"]),
                    "state": random.choice(["NY", "CA", "WA"]),
                    "postal_code": f"{random.randint(10000, 99999)}",
                    "country": "US"
                },
                "room": f"Conference Room {random.choice(['A', 'B', 'C'])}"
            },
            "organizer": {
                "name": f"{random.choice(['John', 'Jane'])} {random.choice(['Manager', 'Director'])}",
                "email": "organizer@company.com",
                "phone": "+1-555-123-4567"
            },
            "attendees": [
                {
                    "name": "Attendee One",
                    "email": "attendee1@company.com",
                    "required": True
                },
                {
                    "name": "Attendee Two",
                    "email": "attendee2@company.com",
                    "required": False
                }
            ],
            "agenda": "1. Introduction\n2. Main Discussion\n3. Action Items\n4. Next Steps",
            "meeting_url": f"https://zoom.us/j/{random.randint(1000000000, 9999999999)}",
            "materials_url": "https://drive.google.com/folder/meeting-materials"
        }
    
    @staticmethod
    def create_activity(days_from_now: int = 32) -> Dict[str, Any]:
        """Create activity segment data."""
        start_time = datetime.now() + timedelta(days=days_from_now, hours=random.randint(8, 18))
        duration = random.randint(2, 6)
        end_time = start_time + timedelta(hours=duration)
        
        activities = [
            {"name": "City Tour", "type": "Sightseeing"},
            {"name": "Museum Visit", "type": "Cultural"},
            {"name": "Theme Park", "type": "Entertainment"},
            {"name": "Dinner Cruise", "type": "Dining"},
            {"name": "Helicopter Tour", "type": "Adventure"}
        ]
        
        activity = random.choice(activities)
        
        return {
            "segment_type": "ACTIVITY",
            "status": "CONFIRMED",
            "start_datetime": start_time.isoformat(),
            "end_datetime": end_time.isoformat(),
            "activity_name": activity["name"],
            "activity_type": activity["type"],
            "location": {
                "venue_name": f"{activity['name']} Center",
                "address": {
                    "street_1": f"{random.randint(100, 999)} Tourist Ave",
                    "city": random.choice(["New York", "Los Angeles", "Miami", "Las Vegas"]),
                    "state": random.choice(["NY", "CA", "FL", "NV"]),
                    "postal_code": f"{random.randint(10000, 99999)}",
                    "country": "US"
                }
            },
            "confirmation_number": ''.join(random.choices(string.ascii_uppercase + string.digits, k=8)),
            "voucher_number": f"VOUCHER-{random.randint(10000, 99999)}",
            "provider": {
                "name": f"{activity['name']} Company",
                "contact_phone": f"+1-800-{random.randint(100, 999)}-{random.randint(1000, 9999)}"
            },
            "number_of_participants": random.randint(1, 4),
            "price": {
                "amount": str(random.randint(50, 500)),
                "currency": "USD"
            },
            "inclusions": ["Admission", "Guide", "Equipment"],
            "exclusions": ["Food", "Transportation"],
            "meeting_point": "Main entrance",
            "cancellation_policy": "48 hours notice required"
        }
    
    @staticmethod
    def create_transfer(days_from_now: int = 30) -> Dict[str, Any]:
        """Create transfer segment data."""
        start_time = datetime.now() + timedelta(days=days_from_now, hours=random.randint(6, 20))
        duration = random.uniform(0.5, 2)
        end_time = start_time + timedelta(hours=duration)
        
        return {
            "segment_type": "TRANSFER",
            "status": "CONFIRMED",
            "start_datetime": start_time.isoformat(),
            "end_datetime": end_time.isoformat(),
            "transfer_type": random.choice(["PRIVATE", "SHARED", "SHUTTLE"]),
            "pickup_location": {
                "location_type": random.choice(["HOTEL", "AIRPORT", "ADDRESS"]),
                "name": "Pickup Location",
                "address": {
                    "street_1": "123 Pickup St",
                    "city": "New York",
                    "state": "NY",
                    "country": "US"
                }
            },
            "dropoff_location": {
                "location_type": random.choice(["HOTEL", "AIRPORT", "ADDRESS"]),
                "name": "Dropoff Location",
                "address": {
                    "street_1": "456 Dropoff Ave",
                    "city": "New York",
                    "state": "NY",
                    "country": "US"
                }
            },
            "service_provider": {
                "name": f"{random.choice(['Elite', 'Premium', 'Express'])} Car Service",
                "contact_phone": f"+1-555-{random.randint(100, 999)}-{random.randint(1000, 9999)}"
            },
            "vehicle_type": random.choice(["Sedan", "SUV", "Van", "Luxury"]),
            "confirmation_number": ''.join(random.choices(string.ascii_uppercase + string.digits, k=8)),
            "number_of_passengers": random.randint(1, 4),
            "luggage_allowance": "2 bags per person",
            "price": {
                "amount": str(random.randint(50, 200)),
                "currency": "USD"
            },
            "includes_gratuity": random.choice([True, False])
        }
    
    @staticmethod
    def create_custom(
        days_from_now: int = 33,
        title: str = "Custom Event"
    ) -> Dict[str, Any]:
        """Create custom segment data."""
        start_time = datetime.now() + timedelta(days=days_from_now, hours=12)
        end_time = start_time + timedelta(hours=2)
        
        return {
            "segment_type": "CUSTOM",
            "status": random.choice(["TENTATIVE", "CONFIRMED"]),
            "start_datetime": start_time.isoformat(),
            "end_datetime": end_time.isoformat(),
            "title": title,
            "description": f"Custom event: {title}",
            "location": {
                "name": "Custom Venue",
                "address": {
                    "street_1": "789 Custom Lane",
                    "city": "New York",
                    "state": "NY",
                    "country": "US"
                }
            },
            "category": random.choice(["Dining", "Entertainment", "Business", "Personal"]),
            "custom_fields": {
                "field1": "value1",
                "field2": "value2",
                "notes": "Custom segment for testing"
            }
        }


class ScenarioFactory:
    """Factory for creating complete test scenarios."""
    
    @staticmethod
    def create_overlapping_segments() -> List[Dict[str, Any]]:
        """Create segments that overlap in time."""
        base_time = datetime.now() + timedelta(days=30, hours=10)
        
        return [
            {
                "segment_type": "MEETING",
                "status": "CONFIRMED",
                "start_datetime": base_time.isoformat(),
                "end_datetime": (base_time + timedelta(hours=2)).isoformat(),
                "title": "Meeting 1"
            },
            {
                "segment_type": "MEETING",
                "status": "CONFIRMED",
                "start_datetime": (base_time + timedelta(hours=1)).isoformat(),  # Overlaps!
                "end_datetime": (base_time + timedelta(hours=3)).isoformat(),
                "title": "Meeting 2"
            }
        ]
    
    @staticmethod
    def create_invalid_date_sequence() -> List[Dict[str, Any]]:
        """Create segments with invalid date sequence."""
        return [
            SegmentFactory.create_flight(days_from_now=35),  # Later flight
            SegmentFactory.create_flight(days_from_now=30)   # Earlier flight after later one
        ]
    
    @staticmethod
    def create_edge_case_prices() -> List[Dict[str, Any]]:
        """Create segments with edge case prices."""
        segments = []
        
        # Zero price
        zero_price = SegmentFactory.create_hotel()
        zero_price["price"] = {"amount": "0.00", "currency": "USD"}
        segments.append(zero_price)
        
        # Very high price
        high_price = SegmentFactory.create_flight()
        high_price["price"] = {"amount": "99999.99", "currency": "USD"}
        segments.append(high_price)
        
        # Multiple currencies
        eur_price = SegmentFactory.create_activity()
        eur_price["price"] = {"amount": "150.00", "currency": "EUR"}
        segments.append(eur_price)
        
        return segments