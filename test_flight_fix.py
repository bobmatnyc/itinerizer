#!/usr/bin/env python3
"""Test script to verify the FlightSegment infinite recursion fix"""

from datetime import datetime, date
from uuid import uuid4
from src.itinerizer.models import FlightSegment, HotelSegment, Company, Location, Address

def test_flight_segment_creation():
    """Test that FlightSegment can be created without infinite recursion"""
    print("Testing FlightSegment creation...")
    
    try:
        flight = FlightSegment(
            flight_number="UA123",
            airline=Company(name="United Airlines", code="UA"),
            origin=Location(
                code="SFO",
                name="San Francisco International Airport",
                address=Address(
                    city="San Francisco",
                    state="CA",
                    country="US"
                )
            ),
            destination=Location(
                code="JFK",
                name="John F. Kennedy International Airport",
                address=Address(
                    city="New York",
                    state="NY",
                    country="US"
                )
            ),
            departure_datetime=datetime(2024, 3, 15, 8, 0),
            arrival_datetime=datetime(2024, 3, 15, 16, 30),
            traveler_ids=[uuid4()],
            cabin="BUSINESS"
        )
        
        # Verify the sync worked correctly
        assert flight.start_datetime == flight.departure_datetime
        assert flight.end_datetime == flight.arrival_datetime
        print("✅ FlightSegment created successfully!")
        print(f"   - Flight: {flight.flight_number}")
        print(f"   - Departure: {flight.departure_datetime}")
        print(f"   - Arrival: {flight.arrival_datetime}")
        print(f"   - Start time synced: {flight.start_datetime}")
        print(f"   - End time synced: {flight.end_datetime}")
        return True
        
    except RecursionError as e:
        print(f"❌ FAILED: Infinite recursion detected: {e}")
        return False
    except Exception as e:
        print(f"❌ FAILED: {e}")
        return False

def test_hotel_segment_creation():
    """Test that HotelSegment can be created without infinite recursion"""
    print("\nTesting HotelSegment creation...")
    
    try:
        hotel = HotelSegment(
            property=Company(name="Marriott Times Square", code="MAR"),
            location=Location(
                name="Times Square",
                address=Address(
                    street="1535 Broadway",
                    city="New York",
                    state="NY",
                    country="US",
                    postal_code="10036"
                )
            ),
            check_in_date=date(2024, 3, 15),
            check_out_date=date(2024, 3, 18),
            traveler_ids=[uuid4()],
            room_type="King Suite"
        )
        
        # Verify the sync worked correctly
        assert hotel.start_datetime.date() == hotel.check_in_date
        assert hotel.end_datetime.date() == hotel.check_out_date
        print("✅ HotelSegment created successfully!")
        print(f"   - Hotel: {hotel.property.name}")
        print(f"   - Check-in: {hotel.check_in_date}")
        print(f"   - Check-out: {hotel.check_out_date}")
        print(f"   - Start datetime synced: {hotel.start_datetime}")
        print(f"   - End datetime synced: {hotel.end_datetime}")
        return True
        
    except RecursionError as e:
        print(f"❌ FAILED: Infinite recursion detected: {e}")
        return False
    except Exception as e:
        print(f"❌ FAILED: {e}")
        return False

def test_validation_errors():
    """Test that validation still works correctly"""
    print("\nTesting validation errors...")
    
    # Test arrival before departure
    try:
        flight = FlightSegment(
            flight_number="UA456",
            airline=Company(name="United Airlines", code="UA"),
            origin=Location(
                code="LAX",
                name="Los Angeles International Airport",
                address=Address(city="Los Angeles", state="CA", country="US")
            ),
            destination=Location(
                code="SFO", 
                name="San Francisco International Airport",
                address=Address(city="San Francisco", state="CA", country="US")
            ),
            departure_datetime=datetime(2024, 3, 15, 10, 0),
            arrival_datetime=datetime(2024, 3, 15, 9, 0),  # Before departure!
            traveler_ids=[uuid4()]
        )
        print("❌ FAILED: Should have raised validation error for arrival before departure")
        return False
    except ValueError as e:
        if "arrival must be after departure" in str(e):
            print("✅ Validation correctly caught arrival before departure")
            return True
        else:
            print(f"❌ FAILED: Wrong error: {e}")
            return False
    except Exception as e:
        print(f"❌ FAILED: Unexpected error: {e}")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("Testing FlightSegment and HotelSegment Recursion Fix")
    print("=" * 60)
    
    results = []
    results.append(test_flight_segment_creation())
    results.append(test_hotel_segment_creation())
    results.append(test_validation_errors())
    
    print("\n" + "=" * 60)
    if all(results):
        print("✅ ALL TESTS PASSED - The infinite recursion bug is fixed!")
    else:
        print("❌ SOME TESTS FAILED - Please review the output above")
    print("=" * 60)