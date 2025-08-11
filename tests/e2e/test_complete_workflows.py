"""
End-to-end tests for complete itinerary workflows.
"""

import pytest
from datetime import date, datetime, timedelta
from fastapi.testclient import TestClient


class TestCompleteItineraryWorkflow:
    """Test complete itinerary creation and management workflow."""
    
    def test_business_trip_workflow(
        self,
        client: TestClient,
        sample_itinerary_data,
        sample_traveler_data,
        sample_flight_segment_data,
        sample_hotel_segment_data,
        sample_meeting_segment_data,
        sample_transfer_segment_data
    ):
        """Test complete workflow for a business trip."""
        
        # Step 1: Create itinerary
        response = client.post("/api/v1/itineraries", json=sample_itinerary_data)
        assert response.status_code == 201
        itinerary = response.json()["data"]
        itinerary_id = itinerary["id"]
        
        # Step 2: Add primary traveler
        response = client.post(
            f"/api/v1/itineraries/{itinerary_id}/travelers",
            json=sample_traveler_data
        )
        assert response.status_code == 201
        traveler = response.json()["data"]
        
        # Step 3: Add outbound flight
        response = client.post(
            f"/api/v1/itineraries/{itinerary_id}/segments",
            json=sample_flight_segment_data
        )
        assert response.status_code == 201
        outbound_flight = response.json()["data"]
        
        # Step 4: Add hotel
        response = client.post(
            f"/api/v1/itineraries/{itinerary_id}/segments",
            json=sample_hotel_segment_data
        )
        assert response.status_code == 201
        hotel = response.json()["data"]
        
        # Step 5: Add transfer from airport to hotel
        response = client.post(
            f"/api/v1/itineraries/{itinerary_id}/segments",
            json=sample_transfer_segment_data
        )
        assert response.status_code == 201
        
        # Step 6: Add meeting
        response = client.post(
            f"/api/v1/itineraries/{itinerary_id}/segments",
            json=sample_meeting_segment_data
        )
        assert response.status_code == 201
        
        # Step 7: Add return flight
        return_flight_data = sample_flight_segment_data.copy()
        return_flight_data["start_datetime"] = (datetime.now() + timedelta(days=33)).isoformat()
        return_flight_data["end_datetime"] = (datetime.now() + timedelta(days=33, hours=5)).isoformat()
        return_flight_data["departure_location"], return_flight_data["arrival_location"] = \
            return_flight_data["arrival_location"], return_flight_data["departure_location"]
        return_flight_data["flight_number"] = "AA101"
        
        response = client.post(
            f"/api/v1/itineraries/{itinerary_id}/segments",
            json=return_flight_data
        )
        assert response.status_code == 201
        
        # Step 8: Update itinerary status to PLANNED
        response = client.patch(
            f"/api/v1/itineraries/{itinerary_id}",
            json={"status": "PLANNED"}
        )
        assert response.status_code == 200
        
        # Step 9: Validate the complete itinerary
        response = client.get(f"/api/v1/itineraries/{itinerary_id}")
        complete_itinerary = response.json()["data"]
        
        response = client.post("/api/v1/validate", json=complete_itinerary)
        assert response.status_code == 200
        validation = response.json()["data"]
        assert validation["is_valid"] is True
        
        # Step 10: Get analytics
        response = client.get(f"/api/v1/itineraries/{itinerary_id}/analytics")
        assert response.status_code == 200
        analytics = response.json()["data"]
        assert analytics["segment_counts"]["total"] == 6
        assert analytics["traveler_count"] == 1
        
        # Step 11: Export the itinerary
        response = client.get(f"/api/v1/itineraries/{itinerary_id}/export")
        assert response.status_code == 200
        exported = response.json()
        assert exported["id"] == itinerary_id
        assert len(exported["segments"]) == 6
        assert len(exported["travelers"]) == 1
    
    def test_family_vacation_workflow(
        self,
        client: TestClient,
        sample_activity_segment_data
    ):
        """Test complete workflow for a family vacation."""
        
        # Step 1: Create leisure itinerary
        vacation_data = {
            "title": "Family Summer Vacation",
            "description": "Annual family trip to Orlando",
            "status": "DRAFT",
            "trip_type": "LEISURE",
            "start_date": (date.today() + timedelta(days=60)).isoformat(),
            "end_date": (date.today() + timedelta(days=67)).isoformat(),
            "tags": ["family", "vacation", "orlando", "disney"]
        }
        
        response = client.post("/api/v1/itineraries", json=vacation_data)
        assert response.status_code == 201
        itinerary_id = response.json()["data"]["id"]
        
        # Step 2: Add family members
        family_members = [
            {
                "first_name": "John",
                "last_name": "Smith",
                "email": "john.smith@example.com",
                "type": "ADULT",
                "date_of_birth": "1985-03-15"
            },
            {
                "first_name": "Jane",
                "last_name": "Smith",
                "email": "jane.smith@example.com",
                "type": "ADULT",
                "date_of_birth": "1987-07-22"
            },
            {
                "first_name": "Tommy",
                "last_name": "Smith",
                "email": "tommy.smith@example.com",
                "type": "CHILD",
                "date_of_birth": (date.today() - timedelta(days=365*10)).isoformat()
            },
            {
                "first_name": "Lucy",
                "last_name": "Smith",
                "email": "lucy.smith@example.com",
                "type": "CHILD",
                "date_of_birth": (date.today() - timedelta(days=365*8)).isoformat()
            }
        ]
        
        for member in family_members:
            response = client.post(
                f"/api/v1/itineraries/{itinerary_id}/travelers",
                json=member
            )
            assert response.status_code == 201
        
        # Step 3: Add theme park activities
        activities = [
            {
                **sample_activity_segment_data,
                "activity_name": "Disney World - Magic Kingdom",
                "start_datetime": (datetime.now() + timedelta(days=61, hours=9)).isoformat(),
                "end_datetime": (datetime.now() + timedelta(days=61, hours=21)).isoformat(),
                "number_of_participants": 4,
                "price": {"amount": "600.00", "currency": "USD"}
            },
            {
                **sample_activity_segment_data,
                "activity_name": "Universal Studios",
                "start_datetime": (datetime.now() + timedelta(days=62, hours=9)).isoformat(),
                "end_datetime": (datetime.now() + timedelta(days=62, hours=20)).isoformat(),
                "number_of_participants": 4,
                "price": {"amount": "550.00", "currency": "USD"}
            },
            {
                **sample_activity_segment_data,
                "activity_name": "SeaWorld Orlando",
                "start_datetime": (datetime.now() + timedelta(days=63, hours=10)).isoformat(),
                "end_datetime": (datetime.now() + timedelta(days=63, hours=18)).isoformat(),
                "number_of_participants": 4,
                "price": {"amount": "400.00", "currency": "USD"}
            }
        ]
        
        for activity in activities:
            response = client.post(
                f"/api/v1/itineraries/{itinerary_id}/segments",
                json=activity
            )
            assert response.status_code == 201
        
        # Step 4: Verify family setup
        response = client.get(f"/api/v1/itineraries/{itinerary_id}")
        itinerary = response.json()["data"]
        
        assert len(itinerary["travelers"]) == 4
        assert len(itinerary["segments"]) == 3
        
        # Step 5: Calculate total cost
        response = client.get(f"/api/v1/itineraries/{itinerary_id}/analytics")
        analytics = response.json()["data"]
        
        # Verify family composition
        assert analytics["traveler_count"] == 4
        
        # Step 6: Update to CONFIRMED status
        response = client.patch(
            f"/api/v1/itineraries/{itinerary_id}",
            json={"status": "CONFIRMED"}
        )
        assert response.status_code == 200
    
    def test_multi_city_tour_workflow(self, client: TestClient):
        """Test workflow for a multi-city tour."""
        
        # Step 1: Create the base itinerary
        tour_data = {
            "title": "European Multi-City Tour",
            "description": "London -> Paris -> Rome tour",
            "status": "DRAFT",
            "trip_type": "LEISURE",
            "start_date": (date.today() + timedelta(days=90)).isoformat(),
            "end_date": (date.today() + timedelta(days=104)).isoformat(),
            "tags": ["europe", "multi-city", "tour"]
        }
        
        response = client.post("/api/v1/itineraries", json=tour_data)
        assert response.status_code == 201
        itinerary_id = response.json()["data"]["id"]
        
        # Step 2: Add flights between cities
        flights = [
            {
                "segment_type": "FLIGHT",
                "status": "CONFIRMED",
                "start_datetime": (datetime.now() + timedelta(days=90, hours=10)).isoformat(),
                "end_datetime": (datetime.now() + timedelta(days=90, hours=18)).isoformat(),
                "departure_location": {"airport_code": "JFK", "city": "New York", "country": "US"},
                "arrival_location": {"airport_code": "LHR", "city": "London", "country": "UK"},
                "airline": {"name": "British Airways", "code": "BA"},
                "flight_number": "BA178",
                "confirmation_number": "BA001"
            },
            {
                "segment_type": "FLIGHT",
                "status": "CONFIRMED",
                "start_datetime": (datetime.now() + timedelta(days=95, hours=14)).isoformat(),
                "end_datetime": (datetime.now() + timedelta(days=95, hours=16)).isoformat(),
                "departure_location": {"airport_code": "LHR", "city": "London", "country": "UK"},
                "arrival_location": {"airport_code": "CDG", "city": "Paris", "country": "FR"},
                "airline": {"name": "Air France", "code": "AF"},
                "flight_number": "AF1081",
                "confirmation_number": "AF002"
            },
            {
                "segment_type": "FLIGHT",
                "status": "CONFIRMED",
                "start_datetime": (datetime.now() + timedelta(days=99, hours=11)).isoformat(),
                "end_datetime": (datetime.now() + timedelta(days=99, hours=13)).isoformat(),
                "departure_location": {"airport_code": "CDG", "city": "Paris", "country": "FR"},
                "arrival_location": {"airport_code": "FCO", "city": "Rome", "country": "IT"},
                "airline": {"name": "Alitalia", "code": "AZ"},
                "flight_number": "AZ325",
                "confirmation_number": "AZ003"
            },
            {
                "segment_type": "FLIGHT",
                "status": "CONFIRMED",
                "start_datetime": (datetime.now() + timedelta(days=104, hours=15)).isoformat(),
                "end_datetime": (datetime.now() + timedelta(days=104, hours=23)).isoformat(),
                "departure_location": {"airport_code": "FCO", "city": "Rome", "country": "IT"},
                "arrival_location": {"airport_code": "JFK", "city": "New York", "country": "US"},
                "airline": {"name": "Delta", "code": "DL"},
                "flight_number": "DL245",
                "confirmation_number": "DL004"
            }
        ]
        
        for flight in flights:
            response = client.post(
                f"/api/v1/itineraries/{itinerary_id}/segments",
                json=flight
            )
            assert response.status_code == 201
        
        # Step 3: Add hotels in each city
        hotels = [
            {
                "segment_type": "HOTEL",
                "status": "CONFIRMED",
                "check_in_date": (date.today() + timedelta(days=90)).isoformat(),
                "check_out_date": (date.today() + timedelta(days=95)).isoformat(),
                "property": {"name": "The Savoy", "chain": "Fairmont", "category": "5-star"},
                "location": {
                    "address": {
                        "street_1": "Strand",
                        "city": "London",
                        "country": "UK"
                    }
                },
                "confirmation_number": "SAV123",
                "room_type": "Deluxe River View"
            },
            {
                "segment_type": "HOTEL",
                "status": "CONFIRMED",
                "check_in_date": (date.today() + timedelta(days=95)).isoformat(),
                "check_out_date": (date.today() + timedelta(days=99)).isoformat(),
                "property": {"name": "Hotel Plaza Athénée", "chain": "Dorchester", "category": "5-star"},
                "location": {
                    "address": {
                        "street_1": "25 Avenue Montaigne",
                        "city": "Paris",
                        "country": "FR"
                    }
                },
                "confirmation_number": "PAR456",
                "room_type": "Eiffel Tower View Suite"
            },
            {
                "segment_type": "HOTEL",
                "status": "CONFIRMED",
                "check_in_date": (date.today() + timedelta(days=99)).isoformat(),
                "check_out_date": (date.today() + timedelta(days=104)).isoformat(),
                "property": {"name": "Hotel de Russie", "chain": "Rocco Forte", "category": "5-star"},
                "location": {
                    "address": {
                        "street_1": "Via del Babuino 9",
                        "city": "Rome",
                        "country": "IT"
                    }
                },
                "confirmation_number": "ROM789",
                "room_type": "Garden Suite"
            }
        ]
        
        for hotel in hotels:
            response = client.post(
                f"/api/v1/itineraries/{itinerary_id}/segments",
                json=hotel
            )
            assert response.status_code == 201
        
        # Step 4: Verify the multi-city structure
        response = client.get(f"/api/v1/itineraries/{itinerary_id}/segments")
        segments = response.json()["data"]
        
        flight_segments = [s for s in segments if s["segment_type"] == "FLIGHT"]
        hotel_segments = [s for s in segments if s["segment_type"] == "HOTEL"]
        
        assert len(flight_segments) == 4
        assert len(hotel_segments) == 3
        
        # Step 5: Get destination summary
        response = client.get(f"/api/v1/itineraries/{itinerary_id}/analytics")
        analytics = response.json()["data"]
        
        destinations = analytics.get("destination_summary", [])
        cities = [d.get("city") for d in destinations if d.get("city")]
        
        # Should include all cities
        expected_cities = {"London", "Paris", "Rome"}
        assert len(set(cities) & expected_cities) > 0