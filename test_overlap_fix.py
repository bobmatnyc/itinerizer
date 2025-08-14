#!/usr/bin/env python3
"""Test realistic business trip scenarios with the new overlap validation"""

from datetime import datetime, date, timedelta
from uuid import uuid4
from src.itinerizer.models import (
    Itinerary, FlightSegment, HotelSegment, MeetingSegment, 
    ActivitySegment, TransferSegment, Company, Location, Address,
    Traveler, TravelerType, SegmentStatus
)
from src.itinerizer.validation import ItineraryValidator

def create_realistic_business_trip():
    """Create a realistic 4-day business trip to NYC"""
    print("Creating realistic 4-day business trip to New York...")
    print("=" * 60)
    
    # Create traveler
    traveler = Traveler(
        id=uuid4(),
        type=TravelerType.ADULT,
        first_name="John",
        last_name="Doe",
        email="john.doe@company.com"
    )
    
    # Create itinerary
    itinerary = Itinerary(
        title="Q4 Planning Meeting - New York",
        description="Annual planning meeting with NYC team",
        start_date=date(2024, 3, 15),
        end_date=date(2024, 3, 18),
        travelers=[traveler],
        trip_type="BUSINESS"
    )
    
    # Day 1: Outbound flight
    flight_out = FlightSegment(
        flight_number="UA325",
        airline=Company(name="United Airlines", code="UA"),
        origin=Location(
            code="SFO",
            name="San Francisco International",
            address=Address(city="San Francisco", state="CA", country="US")
        ),
        destination=Location(
            code="EWR",
            name="Newark Liberty International",
            address=Address(city="Newark", state="NJ", country="US")
        ),
        departure_datetime=datetime(2024, 3, 15, 8, 0),
        arrival_datetime=datetime(2024, 3, 15, 16, 30),
        traveler_ids=[traveler.id],
        status=SegmentStatus.CONFIRMED
    )
    
    # Airport transfer to hotel
    transfer_to_hotel = TransferSegment(
        transfer_type="TAXI",
        pickup_location=Location(
            name="Newark Airport",
            address=Address(city="Newark", state="NJ", country="US")
        ),
        dropoff_location=Location(
            name="Marriott Marquis Times Square",
            address=Address(
                street="1535 Broadway",
                city="New York",
                state="NY",
                country="US"
            )
        ),
        start_datetime=datetime(2024, 3, 15, 17, 0),
        end_datetime=datetime(2024, 3, 15, 18, 30),
        traveler_ids=[traveler.id]
    )
    
    # Hotel for entire stay (3 nights)
    hotel = HotelSegment(
        property=Company(name="Marriott Marquis Times Square", code="MAR"),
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
        traveler_ids=[traveler.id],
        room_type="King Executive Suite",
        confirmation_number="MAR123456"
    )
    
    # Day 2: Full day of meetings
    meeting1 = MeetingSegment(
        title="Q4 Strategy Planning",
        location=Location(
            name="NYC Office - Conference Room A",
            address=Address(
                street="350 5th Avenue",
                city="New York",
                state="NY",
                country="US"
            )
        ),
        start_datetime=datetime(2024, 3, 16, 9, 0),
        end_datetime=datetime(2024, 3, 16, 12, 0),
        traveler_ids=[traveler.id],
        organizer="Sarah Johnson",
        attendees=["Sarah Johnson", "Mike Chen", "Lisa Park"]
    )
    
    # Lunch break (activity)
    lunch = ActivitySegment(
        name="Team Lunch",
        description="Lunch with NYC team",
        location=Location(
            name="The Smith Restaurant",
            address=Address(
                street="956 2nd Avenue",
                city="New York",
                state="NY",
                country="US"
            )
        ),
        start_datetime=datetime(2024, 3, 16, 12, 30),
        end_datetime=datetime(2024, 3, 16, 14, 0),
        traveler_ids=[traveler.id]
    )
    
    meeting2 = MeetingSegment(
        title="Budget Review",
        location=Location(
            name="NYC Office - Conference Room B",
            address=Address(
                street="350 5th Avenue",
                city="New York",
                state="NY",
                country="US"
            )
        ),
        start_datetime=datetime(2024, 3, 16, 14, 30),
        end_datetime=datetime(2024, 3, 16, 17, 0),
        traveler_ids=[traveler.id],
        organizer="David Williams"
    )
    
    # Evening client dinner
    dinner = ActivitySegment(
        name="Client Dinner",
        description="Dinner with key client stakeholders",
        location=Location(
            name="Eleven Madison Park",
            address=Address(
                street="11 Madison Ave",
                city="New York",
                state="NY",
                country="US"
            )
        ),
        start_datetime=datetime(2024, 3, 16, 19, 0),
        end_datetime=datetime(2024, 3, 16, 22, 0),
        traveler_ids=[traveler.id]
    )
    
    # Day 3: Morning meeting, afternoon free
    meeting3 = MeetingSegment(
        title="Partnership Discussion",
        location=Location(
            name="Client Office",
            address=Address(
                street="200 Park Avenue",
                city="New York",
                state="NY",
                country="US"
            )
        ),
        start_datetime=datetime(2024, 3, 17, 10, 0),
        end_datetime=datetime(2024, 3, 17, 12, 0),
        traveler_ids=[traveler.id]
    )
    
    # Day 4: Return flight
    transfer_to_airport = TransferSegment(
        transfer_type="RIDE_SHARE",
        pickup_location=Location(
            name="Marriott Marquis Times Square",
            address=Address(street="1535 Broadway", city="New York", state="NY", country="US")
        ),
        dropoff_location=Location(
            name="Newark Airport",
            address=Address(city="Newark", state="NJ", country="US")
        ),
        start_datetime=datetime(2024, 3, 18, 13, 0),
        end_datetime=datetime(2024, 3, 18, 14, 30),
        traveler_ids=[traveler.id]
    )
    
    flight_return = FlightSegment(
        flight_number="UA890",
        airline=Company(name="United Airlines", code="UA"),
        origin=Location(
            code="EWR",
            name="Newark Liberty International",
            address=Address(city="Newark", state="NJ", country="US")
        ),
        destination=Location(
            code="SFO",
            name="San Francisco International",
            address=Address(city="San Francisco", state="CA", country="US")
        ),
        departure_datetime=datetime(2024, 3, 18, 16, 0),
        arrival_datetime=datetime(2024, 3, 18, 19, 30),  # Pacific time
        traveler_ids=[traveler.id],
        status=SegmentStatus.CONFIRMED
    )
    
    # Add all segments to itinerary
    segments = [
        flight_out, transfer_to_hotel, hotel,
        meeting1, lunch, meeting2, dinner,
        meeting3,
        transfer_to_airport, flight_return
    ]
    
    for segment in segments:
        itinerary.segments.append(segment)
    
    return itinerary

def test_validation():
    """Test the validation with the new smart overlap rules"""
    print("\nTesting Smart Overlap Validation")
    print("=" * 60)
    
    itinerary = create_realistic_business_trip()
    validator = ItineraryValidator()
    result = validator.validate(itinerary)
    
    print(f"\n📊 Validation Results:")
    print(f"   Valid: {result.is_valid}")
    print(f"   Errors: {len(result.errors)}")
    print(f"   Warnings: {len(result.warnings)}")
    
    if result.errors:
        print("\n❌ Errors:")
        for error in result.errors:
            print(f"   - [{error.code}] {error.message}")
    
    if result.warnings:
        print("\n⚠️  Warnings:")
        for warning in result.warnings:
            print(f"   - [{warning.code}] {warning.message}")
    
    # Analyze the segments
    print("\n📅 Itinerary Timeline:")
    hotel_segments = [s for s in itinerary.segments if s.type.value == "HOTEL"]
    meeting_segments = [s for s in itinerary.segments if s.type.value == "MEETING"]
    activity_segments = [s for s in itinerary.segments if s.type.value == "ACTIVITY"]
    transport_segments = [s for s in itinerary.segments if s.type.value in ["FLIGHT", "TRANSFER"]]
    
    print(f"   - Hotel stays: {len(hotel_segments)}")
    print(f"   - Meetings: {len(meeting_segments)}")
    print(f"   - Activities: {len(activity_segments)}")
    print(f"   - Transportation: {len(transport_segments)}")
    
    # Show overlaps that are ALLOWED
    print("\n✅ Allowed Overlaps (Hotel + Activities):")
    for hotel in hotel_segments:
        overlapping = []
        for meeting in meeting_segments + activity_segments:
            if hotel.start_datetime <= meeting.start_datetime and meeting.end_datetime <= hotel.end_datetime:
                overlapping.append(f"{meeting.type.value}: {getattr(meeting, 'title', getattr(meeting, 'name', 'N/A'))}")
        
        if overlapping:
            print(f"   Hotel ({hotel.check_in_date} to {hotel.check_out_date}) contains:")
            for item in overlapping:
                print(f"      - {item}")
    
    return result.is_valid

def test_invalid_scenario():
    """Test that transportation overlaps are still caught"""
    print("\n\nTesting Invalid Overlap (Double-booked Flights)")
    print("=" * 60)
    
    traveler = Traveler(
        id=uuid4(),
        type=TravelerType.ADULT,
        first_name="Jane",
        last_name="Smith"
    )
    
    itinerary = Itinerary(
        title="Invalid Trip",
        start_date=date(2024, 3, 15),
        end_date=date(2024, 3, 15),
        travelers=[traveler]
    )
    
    # Two overlapping flights (impossible!)
    flight1 = FlightSegment(
        flight_number="AA100",
        airline=Company(name="American Airlines", code="AA"),
        origin=Location(code="LAX", name="LAX", address=Address(city="LA", country="US")),
        destination=Location(code="JFK", name="JFK", address=Address(city="NYC", country="US")),
        departure_datetime=datetime(2024, 3, 15, 10, 0),
        arrival_datetime=datetime(2024, 3, 15, 18, 0),
        traveler_ids=[traveler.id]
    )
    
    flight2 = FlightSegment(
        flight_number="UA200",
        airline=Company(name="United Airlines", code="UA"),
        origin=Location(code="SFO", name="SFO", address=Address(city="SF", country="US")),
        destination=Location(code="BOS", name="BOS", address=Address(city="Boston", country="US")),
        departure_datetime=datetime(2024, 3, 15, 14, 0),  # During flight1!
        arrival_datetime=datetime(2024, 3, 15, 22, 0),
        traveler_ids=[traveler.id]
    )
    
    itinerary.segments = [flight1, flight2]
    
    validator = ItineraryValidator()
    result = validator.validate(itinerary)
    
    print(f"✅ Correctly detected invalid overlap: {not result.is_valid}")
    if result.errors:
        print(f"   Error: {result.errors[0].message}")
    
    return not result.is_valid  # Should be invalid

if __name__ == "__main__":
    print("=" * 60)
    print("Testing Realistic Business Trip Scenarios")
    print("with Smart Overlap Validation (v0.5.2)")
    print("=" * 60)
    
    # Test realistic business trip
    valid_trip = test_validation()
    
    # Test invalid overlaps still caught
    invalid_caught = test_invalid_scenario()
    
    print("\n" + "=" * 60)
    print("FINAL RESULTS:")
    print(f"✅ Realistic business trip validates correctly: {valid_trip}")
    print(f"✅ Invalid overlaps still caught: {invalid_caught}")
    
    if valid_trip and invalid_caught:
        print("\n🎉 SUCCESS! The library now supports real-world business travel!")
        print("   - Hotels can span multiple days")
        print("   - Meetings/activities can occur during hotel stays")
        print("   - Transportation conflicts are still prevented")
    else:
        print("\n❌ Tests failed - review the validation logic")
    print("=" * 60)