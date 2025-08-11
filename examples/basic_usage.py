#!/usr/bin/env python3
"""
Basic usage example for Itinerizer.

This example demonstrates:
- Creating an itinerary
- Adding travelers
- Adding various segment types
- Saving and loading itineraries
- Calculating total prices
"""

from datetime import date, datetime
from decimal import Decimal
from itinerizer import (
    ItineraryManager,
    Traveler,
    TravelerType,
    FlightSegment,
    HotelSegment,
    MeetingSegment,
    ActivitySegment,
    TransferSegment,
    Location,
    Company,
    Money,
    Address,
    LoyaltyProgram,
    ItineraryStatus
)


def main():
    """Run the basic usage example."""
    print("=" * 60)
    print("ITINERIZER - Basic Usage Example")
    print("=" * 60)
    
    # Initialize the manager
    manager = ItineraryManager()
    
    # Create travelers
    print("\n1. Creating travelers...")
    
    adult_traveler = Traveler(
        type=TravelerType.ADULT,
        first_name="Alice",
        last_name="Smith",
        email="alice.smith@example.com",
        phone="+1-555-0100",
        date_of_birth=date(1985, 3, 15),
        passport_number="A12345678",
        passport_expiry=date(2030, 6, 1),
        passport_country="US",
        loyalty_programs=[
            LoyaltyProgram(carrier="UA", number="123456789", tier="Gold"),
            LoyaltyProgram(carrier="HH", number="987654321", tier="Diamond")
        ]
    )
    
    child_traveler = Traveler(
        type=TravelerType.CHILD,
        first_name="Bob",
        last_name="Smith",
        date_of_birth=date(2015, 7, 20)
    )
    
    print(f"  ✓ Created {adult_traveler.first_name} {adult_traveler.last_name}")
    print(f"  ✓ Created {child_traveler.first_name} {child_traveler.last_name}")
    
    # Create the itinerary
    print("\n2. Creating itinerary...")
    
    itinerary = manager.create_itinerary(
        title="Family Vacation to Tokyo",
        start_date=date(2025, 7, 15),
        end_date=date(2025, 7, 25),
        travelers=[adult_traveler, child_traveler],
        trip_type="LEISURE",
        status=ItineraryStatus.PLANNED,
        origin=Location(
            name="San Francisco",
            code="SFO",
            timezone="America/Los_Angeles"
        ),
        destinations=[
            Location(
                name="Tokyo",
                code="TYO",
                timezone="Asia/Tokyo"
            )
        ],
        tags=["family", "summer", "international"]
    )
    
    print(f"  ✓ Created itinerary: {itinerary.title}")
    print(f"    ID: {itinerary.id}")
    print(f"    Status: {itinerary.status}")
    
    # Add flight segments
    print("\n3. Adding flight segments...")
    
    outbound_flight = FlightSegment(
        flight_number="UA837",
        airline=Company(name="United Airlines", code="UA", website="https://united.com"),
        origin=Location(
            name="San Francisco International Airport",
            code="SFO",
            timezone="America/Los_Angeles",
            coordinates={"latitude": 37.6213, "longitude": -122.3790}
        ),
        destination=Location(
            name="Tokyo Narita International Airport",
            code="NRT",
            timezone="Asia/Tokyo",
            coordinates={"latitude": 35.7647, "longitude": 140.3863}
        ),
        departure_datetime=datetime(2025, 7, 15, 11, 30),
        arrival_datetime=datetime(2025, 7, 16, 15, 20),
        traveler_ids=[adult_traveler.id, child_traveler.id],
        cabin="ECONOMY",
        booking_class="W",
        confirmation_number="ABC123",
        seat_assignments={
            str(adult_traveler.id): "23A",
            str(child_traveler.id): "23B"
        },
        total_price=Money(amount=Decimal("2800.00"), currency="USD")
    )
    
    manager.add_segment(itinerary.id, outbound_flight)
    print(f"  ✓ Added outbound flight: {outbound_flight.flight_number}")
    
    return_flight = FlightSegment(
        flight_number="UA838",
        airline=Company(name="United Airlines", code="UA"),
        origin=Location(name="Tokyo Narita International Airport", code="NRT"),
        destination=Location(name="San Francisco International Airport", code="SFO"),
        departure_datetime=datetime(2025, 7, 24, 17, 00),
        arrival_datetime=datetime(2025, 7, 24, 10, 30),  # Same day arrival due to timezone
        traveler_ids=[adult_traveler.id, child_traveler.id],
        cabin="ECONOMY",
        confirmation_number="ABC123",
        total_price=Money(amount=Decimal("2800.00"), currency="USD")
    )
    
    manager.add_segment(itinerary.id, return_flight)
    print(f"  ✓ Added return flight: {return_flight.flight_number}")
    
    # Add hotel segment
    print("\n4. Adding hotel accommodation...")
    
    hotel = HotelSegment(
        property=Company(
            name="Hilton Tokyo",
            code="TYOHI",
            website="https://hilton.com"
        ),
        location=Location(
            name="Hilton Tokyo",
            address=Address(
                street="6-6-2 Nishi-Shinjuku",
                city="Shinjuku-ku",
                state="Tokyo",
                postal_code="160-0023",
                country="JP"
            )
        ),
        check_in_date=date(2025, 7, 16),
        check_out_date=date(2025, 7, 24),
        check_in_time="15:00",
        check_out_time="11:00",
        traveler_ids=[adult_traveler.id, child_traveler.id],
        room_type="Family Room with Twin Beds",
        room_count=1,
        board_basis="BED_BREAKFAST",
        confirmation_number="HTL456789",
        amenities=["WiFi", "Pool", "Gym", "Restaurant", "Kids Club"],
        total_price=Money(amount=Decimal("1800.00"), currency="USD")
    )
    
    manager.add_segment(itinerary.id, hotel)
    print(f"  ✓ Added hotel: {hotel.property.name}")
    print(f"    Check-in: {hotel.check_in_date}")
    print(f"    Check-out: {hotel.check_out_date}")
    
    # Add transfer segments
    print("\n5. Adding airport transfers...")
    
    airport_pickup = TransferSegment(
        transfer_type="PRIVATE",
        pickup_location=Location(name="Tokyo Narita Airport", code="NRT"),
        dropoff_location=Location(name="Hilton Tokyo"),
        start_datetime=datetime(2025, 7, 16, 16, 30),
        end_datetime=datetime(2025, 7, 16, 18, 30),
        traveler_ids=[adult_traveler.id, child_traveler.id],
        provider=Company(name="Tokyo Airport Transfer"),
        vehicle_details="Toyota Alphard Van",
        confirmation_number="TRF789",
        total_price=Money(amount=Decimal("150.00"), currency="USD")
    )
    
    manager.add_segment(itinerary.id, airport_pickup)
    print(f"  ✓ Added airport pickup transfer")
    
    # Add activities
    print("\n6. Adding activities...")
    
    disney_visit = ActivitySegment(
        name="Tokyo Disneyland Visit",
        description="Full day at Tokyo Disneyland with park hopper tickets",
        location=Location(
            name="Tokyo Disneyland",
            address=Address(
                street="1-1 Maihama",
                city="Urayasu",
                state="Chiba",
                postal_code="279-0031",
                country="JP"
            )
        ),
        start_datetime=datetime(2025, 7, 18, 9, 0),
        end_datetime=datetime(2025, 7, 18, 21, 0),
        traveler_ids=[adult_traveler.id, child_traveler.id],
        category="Theme Park",
        voucher_number="DIS123456",
        total_price=Money(amount=Decimal("280.00"), currency="USD")
    )
    
    manager.add_segment(itinerary.id, disney_visit)
    print(f"  ✓ Added activity: {disney_visit.name}")
    
    temple_tour = ActivitySegment(
        name="Traditional Temple Tour",
        description="Guided tour of Senso-ji Temple and Asakusa district",
        location=Location(name="Senso-ji Temple, Asakusa"),
        start_datetime=datetime(2025, 7, 20, 10, 0),
        end_datetime=datetime(2025, 7, 20, 14, 0),
        traveler_ids=[adult_traveler.id, child_traveler.id],
        category="Cultural Tour",
        provider=Company(name="Tokyo Walking Tours"),
        total_price=Money(amount=Decimal("120.00"), currency="USD")
    )
    
    manager.add_segment(itinerary.id, temple_tour)
    print(f"  ✓ Added activity: {temple_tour.name}")
    
    # Load and display the itinerary
    print("\n7. Loading and displaying itinerary...")
    
    loaded = manager.get_itinerary(itinerary.id)
    if loaded:
        print(f"\n{'-' * 60}")
        print(f"ITINERARY SUMMARY: {loaded.title}")
        print(f"{'-' * 60}")
        print(f"ID: {loaded.id}")
        print(f"Status: {loaded.status}")
        print(f"Duration: {loaded.start_date} to {loaded.end_date}")
        print(f"Travelers: {', '.join(f'{t.first_name} {t.last_name}' for t in loaded.travelers)}")
        print(f"Total Segments: {len(loaded.segments)}")
        
        # Calculate and display total price
        total = loaded.calculate_total_price()
        if total:
            print(f"Total Price: {total.currency} {total.amount}")
        
        # Display timeline
        print(f"\n{'TIMELINE':^60}")
        print(f"{'-' * 60}")
        
        sorted_segments = sorted(loaded.segments, key=lambda s: s.start_datetime)
        for segment in sorted_segments:
            start_str = segment.start_datetime.strftime("%b %d, %H:%M")
            
            if hasattr(segment, 'flight_number'):
                desc = f"Flight {segment.flight_number}: {segment.origin.code} → {segment.destination.code}"
            elif hasattr(segment, 'property'):
                desc = f"Hotel: {segment.property.name}"
            elif hasattr(segment, 'name'):
                desc = f"Activity: {segment.name}"
            elif segment.type == "TRANSFER":
                desc = f"Transfer: {segment.pickup_location.name} → {segment.dropoff_location.name}"
            else:
                desc = segment.type
            
            price_str = f"${segment.total_price.amount}" if segment.total_price else ""
            print(f"{start_str:15} | {desc:35} | {price_str:>8}")
        
        print(f"{'-' * 60}")
        
        # Display some statistics
        print(f"\n{'STATISTICS':^60}")
        print(f"{'-' * 60}")
        
        segment_types = {}
        for seg in loaded.segments:
            segment_types[seg.type] = segment_types.get(seg.type, 0) + 1
        
        for seg_type, count in segment_types.items():
            print(f"  {seg_type:15}: {count}")
        
        # Validate the itinerary
        print(f"\n{'VALIDATION':^60}")
        print(f"{'-' * 60}")
        
        validation = manager.validator.validate(loaded)
        if validation.is_valid:
            print("  ✓ Itinerary is valid")
        else:
            print("  ✗ Validation errors found:")
            for error in validation.errors:
                print(f"    - {error.code}: {error.message}")
        
        if validation.warnings:
            print("  ⚠ Warnings:")
            for warning in validation.warnings:
                print(f"    - {warning.code}: {warning.message}")
    
    # List all itineraries
    print(f"\n{'ALL ITINERARIES':^60}")
    print(f"{'-' * 60}")
    
    all_itineraries = manager.list_itineraries()
    print(f"Total itineraries in system: {len(all_itineraries)}")
    
    # Save location
    print(f"\n{'STORAGE':^60}")
    print(f"{'-' * 60}")
    print(f"Itinerary saved to: data/itineraries/{itinerary.id}.json")
    print(f"Backup available in: data/backups/")
    
    print("\n" + "=" * 60)
    print("Example completed successfully!")
    print("=" * 60)
    
    return itinerary


if __name__ == "__main__":
    itinerary = main()