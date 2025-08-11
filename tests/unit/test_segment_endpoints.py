"""
Unit tests for segment API endpoints.
"""

import pytest
from datetime import datetime, timedelta
from uuid import uuid4
from fastapi.testclient import TestClient


class TestSegmentEndpoints:
    """Test suite for segment CRUD endpoints."""
    
    def test_add_flight_segment(self, client: TestClient, created_itinerary, sample_flight_segment_data):
        """Test adding a flight segment to an itinerary."""
        itinerary_id = created_itinerary["id"]
        
        response = client.post(
            f"/api/v1/itineraries/{itinerary_id}/segments",
            json=sample_flight_segment_data
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["success"] is True
        
        segment = data["data"]
        assert segment["segment_type"] == "FLIGHT"
        assert segment["flight_number"] == sample_flight_segment_data["flight_number"]
        assert segment["confirmation_number"] == sample_flight_segment_data["confirmation_number"]
        assert "id" in segment
        assert "order_index" in segment
    
    def test_add_hotel_segment(self, client: TestClient, created_itinerary, sample_hotel_segment_data):
        """Test adding a hotel segment to an itinerary."""
        itinerary_id = created_itinerary["id"]
        
        response = client.post(
            f"/api/v1/itineraries/{itinerary_id}/segments",
            json=sample_hotel_segment_data
        )
        
        assert response.status_code == 201
        data = response.json()
        segment = data["data"]
        
        assert segment["segment_type"] == "HOTEL"
        assert segment["property"]["name"] == sample_hotel_segment_data["property"]["name"]
        assert segment["room_type"] == sample_hotel_segment_data["room_type"]
        assert segment["number_of_rooms"] == sample_hotel_segment_data["number_of_rooms"]
    
    def test_add_meeting_segment(self, client: TestClient, created_itinerary, sample_meeting_segment_data):
        """Test adding a meeting segment to an itinerary."""
        itinerary_id = created_itinerary["id"]
        
        response = client.post(
            f"/api/v1/itineraries/{itinerary_id}/segments",
            json=sample_meeting_segment_data
        )
        
        assert response.status_code == 201
        data = response.json()
        segment = data["data"]
        
        assert segment["segment_type"] == "MEETING"
        assert segment["title"] == sample_meeting_segment_data["title"]
        assert len(segment["attendees"]) == len(sample_meeting_segment_data["attendees"])
        assert segment["agenda"] == sample_meeting_segment_data["agenda"]
    
    def test_add_activity_segment(self, client: TestClient, created_itinerary, sample_activity_segment_data):
        """Test adding an activity segment to an itinerary."""
        itinerary_id = created_itinerary["id"]
        
        response = client.post(
            f"/api/v1/itineraries/{itinerary_id}/segments",
            json=sample_activity_segment_data
        )
        
        assert response.status_code == 201
        data = response.json()
        segment = data["data"]
        
        assert segment["segment_type"] == "ACTIVITY"
        assert segment["activity_name"] == sample_activity_segment_data["activity_name"]
        assert segment["voucher_number"] == sample_activity_segment_data["voucher_number"]
        assert segment["inclusions"] == sample_activity_segment_data["inclusions"]
    
    def test_add_transfer_segment(self, client: TestClient, created_itinerary, sample_transfer_segment_data):
        """Test adding a transfer segment to an itinerary."""
        itinerary_id = created_itinerary["id"]
        
        response = client.post(
            f"/api/v1/itineraries/{itinerary_id}/segments",
            json=sample_transfer_segment_data
        )
        
        assert response.status_code == 201
        data = response.json()
        segment = data["data"]
        
        assert segment["segment_type"] == "TRANSFER"
        assert segment["transfer_type"] == sample_transfer_segment_data["transfer_type"]
        assert segment["vehicle_type"] == sample_transfer_segment_data["vehicle_type"]
        assert segment["pickup_location"]["name"] == sample_transfer_segment_data["pickup_location"]["name"]
    
    def test_add_custom_segment(self, client: TestClient, created_itinerary, sample_custom_segment_data):
        """Test adding a custom segment to an itinerary."""
        itinerary_id = created_itinerary["id"]
        
        response = client.post(
            f"/api/v1/itineraries/{itinerary_id}/segments",
            json=sample_custom_segment_data
        )
        
        assert response.status_code == 201
        data = response.json()
        segment = data["data"]
        
        assert segment["segment_type"] == "CUSTOM"
        assert segment["title"] == sample_custom_segment_data["title"]
        assert segment["custom_fields"] == sample_custom_segment_data["custom_fields"]
    
    def test_get_all_segments(self, client: TestClient, itinerary_with_segments):
        """Test retrieving all segments for an itinerary."""
        itinerary_id = itinerary_with_segments["id"]
        
        response = client.get(f"/api/v1/itineraries/{itinerary_id}/segments")
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert isinstance(data["data"], list)
        assert len(data["data"]) == 2  # We added 2 segments in the fixture
    
    def test_get_segments_by_type(self, client: TestClient, complete_itinerary):
        """Test filtering segments by type."""
        itinerary_id = complete_itinerary["id"]
        
        # Filter by FLIGHT type
        response = client.get(f"/api/v1/itineraries/{itinerary_id}/segments?segment_type=FLIGHT")
        assert response.status_code == 200
        data = response.json()
        
        for segment in data["data"]:
            assert segment["segment_type"] == "FLIGHT"
    
    def test_get_single_segment(self, client: TestClient, itinerary_with_segments):
        """Test retrieving a single segment."""
        itinerary_id = itinerary_with_segments["id"]
        
        # Get all segments first
        response = client.get(f"/api/v1/itineraries/{itinerary_id}/segments")
        segments = response.json()["data"]
        segment_id = segments[0]["id"]
        
        # Get single segment
        response = client.get(f"/api/v1/itineraries/{itinerary_id}/segments/{segment_id}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"]["id"] == segment_id
    
    def test_update_segment_full(self, client: TestClient, itinerary_with_segments, sample_flight_segment_data):
        """Test full update of a segment."""
        itinerary_id = itinerary_with_segments["id"]
        
        # Get the first segment
        response = client.get(f"/api/v1/itineraries/{itinerary_id}/segments")
        segment_id = response.json()["data"][0]["id"]
        
        # Update the segment
        updated_data = sample_flight_segment_data.copy()
        updated_data["flight_number"] = "AA999"
        updated_data["confirmation_number"] = "XYZ789"
        
        response = client.put(
            f"/api/v1/itineraries/{itinerary_id}/segments/{segment_id}",
            json=updated_data
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["data"]["flight_number"] == "AA999"
        assert data["data"]["confirmation_number"] == "XYZ789"
    
    def test_update_segment_partial(self, client: TestClient, itinerary_with_segments):
        """Test partial update of a segment."""
        itinerary_id = itinerary_with_segments["id"]
        
        # Get the first segment
        response = client.get(f"/api/v1/itineraries/{itinerary_id}/segments")
        segment = response.json()["data"][0]
        segment_id = segment["id"]
        
        # Partial update
        patch_data = {
            "status": "CANCELLED",
            "notes": "Flight cancelled due to weather"
        }
        
        response = client.patch(
            f"/api/v1/itineraries/{itinerary_id}/segments/{segment_id}",
            json=patch_data
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["data"]["status"] == "CANCELLED"
        assert data["data"]["notes"] == patch_data["notes"]
    
    def test_delete_segment(self, client: TestClient, itinerary_with_segments):
        """Test deleting a segment."""
        itinerary_id = itinerary_with_segments["id"]
        
        # Get a segment to delete
        response = client.get(f"/api/v1/itineraries/{itinerary_id}/segments")
        segment_id = response.json()["data"][0]["id"]
        initial_count = len(response.json()["data"])
        
        # Delete the segment
        response = client.delete(f"/api/v1/itineraries/{itinerary_id}/segments/{segment_id}")
        assert response.status_code == 200
        
        # Verify it's deleted
        response = client.get(f"/api/v1/itineraries/{itinerary_id}/segments")
        assert len(response.json()["data"]) == initial_count - 1
    
    def test_reorder_segments(self, client: TestClient, complete_itinerary):
        """Test reordering segments within an itinerary."""
        itinerary_id = complete_itinerary["id"]
        
        # Get current segments
        response = client.get(f"/api/v1/itineraries/{itinerary_id}/segments")
        segments = response.json()["data"]
        segment_ids = [s["id"] for s in segments]
        
        # Reverse the order
        new_order = list(reversed(segment_ids))
        
        response = client.post(
            f"/api/v1/itineraries/{itinerary_id}/segments/reorder",
            json={"segment_ids": new_order}
        )
        
        assert response.status_code == 200
        
        # Verify new order
        response = client.get(f"/api/v1/itineraries/{itinerary_id}/segments")
        reordered_segments = response.json()["data"]
        reordered_ids = [s["id"] for s in reordered_segments]
        
        assert reordered_ids == new_order


class TestSegmentValidation:
    """Test suite for segment validation rules."""
    
    def test_invalid_segment_type(self, client: TestClient, created_itinerary):
        """Test adding segment with invalid type."""
        itinerary_id = created_itinerary["id"]
        
        invalid_data = {
            "segment_type": "INVALID_TYPE",
            "status": "CONFIRMED",
            "start_datetime": datetime.now().isoformat(),
            "end_datetime": (datetime.now() + timedelta(hours=2)).isoformat()
        }
        
        response = client.post(
            f"/api/v1/itineraries/{itinerary_id}/segments",
            json=invalid_data
        )
        
        assert response.status_code == 422
    
    def test_flight_segment_missing_required_fields(self, client: TestClient, created_itinerary):
        """Test flight segment with missing required fields."""
        itinerary_id = created_itinerary["id"]
        
        incomplete_data = {
            "segment_type": "FLIGHT",
            "status": "CONFIRMED"
            # Missing required flight fields
        }
        
        response = client.post(
            f"/api/v1/itineraries/{itinerary_id}/segments",
            json=incomplete_data
        )
        
        assert response.status_code == 422
    
    def test_invalid_datetime_range(self, client: TestClient, created_itinerary, sample_flight_segment_data):
        """Test segment with invalid datetime range."""
        itinerary_id = created_itinerary["id"]
        
        # End before start
        sample_flight_segment_data["start_datetime"] = (datetime.now() + timedelta(days=2)).isoformat()
        sample_flight_segment_data["end_datetime"] = (datetime.now() + timedelta(days=1)).isoformat()
        
        response = client.post(
            f"/api/v1/itineraries/{itinerary_id}/segments",
            json=sample_flight_segment_data
        )
        
        assert response.status_code == 422
    
    def test_invalid_price_format(self, client: TestClient, created_itinerary, sample_hotel_segment_data):
        """Test segment with invalid price format."""
        itinerary_id = created_itinerary["id"]
        
        # Invalid currency code
        sample_hotel_segment_data["price"]["currency"] = "INVALID"
        
        response = client.post(
            f"/api/v1/itineraries/{itinerary_id}/segments",
            json=sample_hotel_segment_data
        )
        
        assert response.status_code == 422
    
    def test_negative_price(self, client: TestClient, created_itinerary, sample_hotel_segment_data):
        """Test segment with negative price."""
        itinerary_id = created_itinerary["id"]
        
        sample_hotel_segment_data["price"]["amount"] = "-100.00"
        
        response = client.post(
            f"/api/v1/itineraries/{itinerary_id}/segments",
            json=sample_hotel_segment_data
        )
        
        assert response.status_code == 422
    
    def test_invalid_coordinates(self, client: TestClient, created_itinerary, sample_hotel_segment_data):
        """Test segment with invalid coordinates."""
        itinerary_id = created_itinerary["id"]
        
        # Invalid latitude (> 90)
        sample_hotel_segment_data["location"]["coordinates"]["latitude"] = 95.0
        
        response = client.post(
            f"/api/v1/itineraries/{itinerary_id}/segments",
            json=sample_hotel_segment_data
        )
        
        assert response.status_code == 422


class TestSegmentBusinessLogic:
    """Test suite for segment business logic."""
    
    def test_segment_auto_ordering(self, client: TestClient, created_itinerary):
        """Test that segments are automatically ordered when added."""
        itinerary_id = created_itinerary["id"]
        
        # Add multiple segments
        for i in range(3):
            segment_data = {
                "segment_type": "CUSTOM",
                "status": "CONFIRMED",
                "start_datetime": (datetime.now() + timedelta(days=i)).isoformat(),
                "end_datetime": (datetime.now() + timedelta(days=i, hours=2)).isoformat(),
                "title": f"Segment {i}",
                "description": f"Test segment {i}"
            }
            client.post(f"/api/v1/itineraries/{itinerary_id}/segments", json=segment_data)
        
        # Get segments and check ordering
        response = client.get(f"/api/v1/itineraries/{itinerary_id}/segments")
        segments = response.json()["data"]
        
        # Verify order indices
        for i, segment in enumerate(segments):
            assert segment["order_index"] == i + 1
    
    def test_segment_reorder_validation(self, client: TestClient, complete_itinerary):
        """Test validation when reordering segments."""
        itinerary_id = complete_itinerary["id"]
        
        # Try to reorder with missing segment IDs
        response = client.post(
            f"/api/v1/itineraries/{itinerary_id}/segments/reorder",
            json={"segment_ids": [str(uuid4())]}  # Non-existent segment
        )
        
        assert response.status_code == 400
    
    def test_cascade_delete_segments(self, client: TestClient, itinerary_with_segments):
        """Test that segments are deleted when itinerary is deleted."""
        itinerary_id = itinerary_with_segments["id"]
        
        # Get segments before deletion
        response = client.get(f"/api/v1/itineraries/{itinerary_id}/segments")
        segment_count = len(response.json()["data"])
        assert segment_count > 0
        
        # Delete itinerary
        response = client.delete(f"/api/v1/itineraries/{itinerary_id}")
        assert response.status_code == 200
        
        # Verify segments are gone (itinerary not found)
        response = client.get(f"/api/v1/itineraries/{itinerary_id}/segments")
        assert response.status_code == 404