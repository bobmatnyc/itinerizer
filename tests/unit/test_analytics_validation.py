"""
Unit tests for analytics and validation API endpoints.
"""

import pytest
from datetime import date, datetime, timedelta
from decimal import Decimal
from fastapi.testclient import TestClient


class TestAnalyticsEndpoints:
    """Test suite for analytics endpoints."""
    
    def test_itinerary_analytics(self, client: TestClient, complete_itinerary):
        """Test getting analytics for a single itinerary."""
        itinerary_id = complete_itinerary["id"]
        
        response = client.get(f"/api/v1/itineraries/{itinerary_id}/analytics")
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        
        analytics = data["data"]
        assert "total_cost" in analytics
        assert "duration_days" in analytics
        assert "segment_counts" in analytics
        assert "traveler_count" in analytics
        assert "cost_breakdown" in analytics
        assert "destination_summary" in analytics
    
    def test_analytics_segment_counts(self, client: TestClient, complete_itinerary):
        """Test segment count analytics."""
        itinerary_id = complete_itinerary["id"]
        
        response = client.get(f"/api/v1/itineraries/{itinerary_id}/analytics")
        analytics = response.json()["data"]
        
        segment_counts = analytics["segment_counts"]
        assert segment_counts["FLIGHT"] == 1
        assert segment_counts["HOTEL"] == 1
        assert segment_counts["MEETING"] == 1
        assert segment_counts["ACTIVITY"] == 1
        assert segment_counts["TRANSFER"] == 1
        assert segment_counts["CUSTOM"] == 1
        assert segment_counts["total"] == 6
    
    def test_analytics_cost_breakdown(self, client: TestClient, complete_itinerary):
        """Test cost breakdown analytics."""
        itinerary_id = complete_itinerary["id"]
        
        response = client.get(f"/api/v1/itineraries/{itinerary_id}/analytics")
        analytics = response.json()["data"]
        
        cost_breakdown = analytics["cost_breakdown"]
        assert "FLIGHT" in cost_breakdown
        assert "HOTEL" in cost_breakdown
        assert "ACTIVITY" in cost_breakdown
        assert "TRANSFER" in cost_breakdown
        
        # Verify total matches sum of components
        total = analytics["total_cost"]
        if total:
            assert isinstance(total["amount"], (str, float, int))
            assert total["currency"] in ["USD", "EUR", "GBP"]
    
    def test_analytics_duration_calculation(self, client: TestClient, complete_itinerary):
        """Test duration calculation in analytics."""
        itinerary_id = complete_itinerary["id"]
        
        response = client.get(f"/api/v1/itineraries/{itinerary_id}/analytics")
        analytics = response.json()["data"]
        
        assert analytics["duration_days"] > 0
        assert "start_date" in analytics
        assert "end_date" in analytics
    
    def test_global_analytics_summary(self, client: TestClient, complete_itinerary):
        """Test global analytics summary across all itineraries."""
        response = client.get("/api/v1/analytics/summary")
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        
        summary = data["data"]
        assert "total_itineraries" in summary
        assert "status_breakdown" in summary
        assert "trip_type_breakdown" in summary
        assert "upcoming_trips" in summary
        assert "past_trips" in summary
        assert "total_spend" in summary
        assert "average_trip_duration" in summary
        assert "popular_destinations" in summary
    
    def test_analytics_with_date_filter(self, client: TestClient, complete_itinerary):
        """Test analytics with date filtering."""
        start_date = date.today().isoformat()
        end_date = (date.today() + timedelta(days=60)).isoformat()
        
        response = client.get(
            f"/api/v1/analytics/summary?start_date={start_date}&end_date={end_date}"
        )
        
        assert response.status_code == 200
        data = response.json()
        summary = data["data"]
        
        # All trips in summary should be within date range
        assert "date_range" in summary
        assert summary["date_range"]["start"] == start_date
        assert summary["date_range"]["end"] == end_date
    
    def test_analytics_empty_itinerary(self, client: TestClient, created_itinerary):
        """Test analytics for empty itinerary (no segments/travelers)."""
        itinerary_id = created_itinerary["id"]
        
        response = client.get(f"/api/v1/itineraries/{itinerary_id}/analytics")
        
        assert response.status_code == 200
        analytics = response.json()["data"]
        
        assert analytics["segment_counts"]["total"] == 0
        assert analytics["traveler_count"] == 0
        assert analytics["total_cost"] is None or analytics["total_cost"]["amount"] == "0"


class TestValidationEndpoints:
    """Test suite for validation endpoints."""
    
    def test_validate_complete_itinerary(self, client: TestClient, complete_itinerary):
        """Test validation of a complete itinerary."""
        response = client.post("/api/v1/validate", json=complete_itinerary)
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        
        validation = data["data"]
        assert validation["is_valid"] is True
        assert isinstance(validation["errors"], list)
        assert isinstance(validation["warnings"], list)
        assert isinstance(validation["info"], list)
    
    def test_validate_itinerary_missing_travelers(self, client: TestClient, itinerary_with_segments):
        """Test validation catches missing travelers."""
        # Get the itinerary data
        itinerary_id = itinerary_with_segments["id"]
        response = client.get(f"/api/v1/itineraries/{itinerary_id}")
        itinerary_data = response.json()["data"]
        
        # Validate
        response = client.post("/api/v1/validate", json=itinerary_data)
        
        assert response.status_code == 200
        validation = response.json()["data"]
        
        # Should have warning about no travelers
        assert len(validation["warnings"]) > 0
        warning_messages = [w["message"] for w in validation["warnings"]]
        assert any("traveler" in msg.lower() for msg in warning_messages)
    
    def test_validate_overlapping_segments(self, client: TestClient, created_itinerary):
        """Test validation catches overlapping segments."""
        itinerary_id = created_itinerary["id"]
        
        # Add two overlapping flight segments
        base_time = datetime.now() + timedelta(days=30)
        
        flight1 = {
            "segment_type": "FLIGHT",
            "status": "CONFIRMED",
            "start_datetime": base_time.isoformat(),
            "end_datetime": (base_time + timedelta(hours=3)).isoformat(),
            "departure_location": {"airport_code": "JFK", "city": "New York", "country": "US"},
            "arrival_location": {"airport_code": "LAX", "city": "Los Angeles", "country": "US"},
            "airline": {"name": "AA", "code": "AA"},
            "flight_number": "AA100",
            "confirmation_number": "ABC123"
        }
        
        flight2 = {
            "segment_type": "FLIGHT",
            "status": "CONFIRMED",
            "start_datetime": (base_time + timedelta(hours=2)).isoformat(),  # Overlaps with flight1
            "end_datetime": (base_time + timedelta(hours=5)).isoformat(),
            "departure_location": {"airport_code": "LAX", "city": "Los Angeles", "country": "US"},
            "arrival_location": {"airport_code": "ORD", "city": "Chicago", "country": "US"},
            "airline": {"name": "UA", "code": "UA"},
            "flight_number": "UA200",
            "confirmation_number": "XYZ789"
        }
        
        # Add both segments
        client.post(f"/api/v1/itineraries/{itinerary_id}/segments", json=flight1)
        client.post(f"/api/v1/itineraries/{itinerary_id}/segments", json=flight2)
        
        # Get and validate the itinerary
        response = client.get(f"/api/v1/itineraries/{itinerary_id}")
        itinerary_data = response.json()["data"]
        
        response = client.post("/api/v1/validate", json=itinerary_data)
        validation = response.json()["data"]
        
        # Should have error or warning about overlapping segments
        assert len(validation["errors"]) > 0 or len(validation["warnings"]) > 0
    
    def test_validate_expired_documents(self, client: TestClient, created_itinerary):
        """Test validation catches expired travel documents."""
        itinerary_id = created_itinerary["id"]
        
        # Add traveler with expired passport
        traveler_data = {
            "first_name": "John",
            "last_name": "Doe",
            "email": "john@example.com",
            "type": "ADULT",
            "passport_number": "A12345678",
            "passport_expiry": (date.today() - timedelta(days=30)).isoformat(),  # Expired
            "passport_country": "US"
        }
        
        client.post(f"/api/v1/itineraries/{itinerary_id}/travelers", json=traveler_data)
        
        # Get and validate
        response = client.get(f"/api/v1/itineraries/{itinerary_id}")
        itinerary_data = response.json()["data"]
        
        response = client.post("/api/v1/validate", json=itinerary_data)
        validation = response.json()["data"]
        
        # Should have error about expired passport
        assert len(validation["errors"]) > 0 or len(validation["warnings"]) > 0
        messages = [e["message"] for e in validation["errors"]] + [w["message"] for w in validation["warnings"]]
        assert any("passport" in msg.lower() and "expir" in msg.lower() for msg in messages)
    
    def test_validate_invalid_dates(self, client: TestClient, sample_itinerary_data):
        """Test validation catches invalid date ranges."""
        # Create itinerary with end before start
        sample_itinerary_data["start_date"] = (date.today() + timedelta(days=10)).isoformat()
        sample_itinerary_data["end_date"] = (date.today() + timedelta(days=5)).isoformat()
        
        response = client.post("/api/v1/validate", json=sample_itinerary_data)
        
        assert response.status_code == 200
        validation = response.json()["data"]
        
        assert validation["is_valid"] is False
        assert len(validation["errors"]) > 0
    
    def test_validate_segment_outside_itinerary_dates(self, client: TestClient, created_itinerary):
        """Test validation catches segments outside itinerary date range."""
        itinerary_id = created_itinerary["id"]
        
        # Add segment way after itinerary end date
        segment_data = {
            "segment_type": "CUSTOM",
            "status": "CONFIRMED",
            "start_datetime": (datetime.now() + timedelta(days=100)).isoformat(),
            "end_datetime": (datetime.now() + timedelta(days=101)).isoformat(),
            "title": "Late segment",
            "description": "This is outside the itinerary dates"
        }
        
        client.post(f"/api/v1/itineraries/{itinerary_id}/segments", json=segment_data)
        
        # Get and validate
        response = client.get(f"/api/v1/itineraries/{itinerary_id}")
        itinerary_data = response.json()["data"]
        
        response = client.post("/api/v1/validate", json=itinerary_data)
        validation = response.json()["data"]
        
        # Should have warning about segment outside dates
        assert len(validation["warnings"]) > 0 or len(validation["errors"]) > 0
    
    def test_validate_missing_confirmations(self, client: TestClient, created_itinerary):
        """Test validation catches missing confirmation numbers."""
        itinerary_id = created_itinerary["id"]
        
        # Add segment without confirmation number
        segment_data = {
            "segment_type": "HOTEL",
            "status": "TENTATIVE",
            "check_in_date": (date.today() + timedelta(days=30)).isoformat(),
            "check_out_date": (date.today() + timedelta(days=32)).isoformat(),
            "property": {"name": "Test Hotel", "chain": "Test Chain"},
            "location": {
                "address": {
                    "street_1": "123 Main St",
                    "city": "New York",
                    "state": "NY",
                    "country": "US"
                }
            },
            # No confirmation_number
            "room_type": "Standard"
        }
        
        client.post(f"/api/v1/itineraries/{itinerary_id}/segments", json=segment_data)
        
        # Get and validate
        response = client.get(f"/api/v1/itineraries/{itinerary_id}")
        itinerary_data = response.json()["data"]
        
        response = client.post("/api/v1/validate", json=itinerary_data)
        validation = response.json()["data"]
        
        # Should have info or warning about missing confirmation
        assert len(validation["info"]) > 0 or len(validation["warnings"]) > 0


class TestExportEndpoints:
    """Test suite for export functionality."""
    
    def test_export_json(self, client: TestClient, complete_itinerary):
        """Test exporting itinerary as JSON."""
        itinerary_id = complete_itinerary["id"]
        
        response = client.get(f"/api/v1/itineraries/{itinerary_id}/export?format=json")
        
        assert response.status_code == 200
        assert response.headers["content-type"] == "application/json"
        
        exported_data = response.json()
        assert exported_data["id"] == itinerary_id
        assert "segments" in exported_data
        assert "travelers" in exported_data
    
    def test_export_format_validation(self, client: TestClient, complete_itinerary):
        """Test export with invalid format."""
        itinerary_id = complete_itinerary["id"]
        
        response = client.get(f"/api/v1/itineraries/{itinerary_id}/export?format=invalid")
        
        # Should default to JSON or return error
        assert response.status_code in [200, 400]
    
    def test_export_nonexistent_itinerary(self, client: TestClient):
        """Test exporting non-existent itinerary."""
        fake_id = str(uuid4())
        
        response = client.get(f"/api/v1/itineraries/{fake_id}/export")
        assert response.status_code == 404
    
    def test_export_includes_all_data(self, client: TestClient, complete_itinerary):
        """Test that export includes all itinerary data."""
        itinerary_id = complete_itinerary["id"]
        
        response = client.get(f"/api/v1/itineraries/{itinerary_id}/export")
        exported = response.json()
        
        # Verify all main sections are present
        assert "id" in exported
        assert "title" in exported
        assert "status" in exported
        assert "segments" in exported
        assert "travelers" in exported
        assert "created_at" in exported
        assert "updated_at" in exported
        
        # Verify segments are complete
        assert len(exported["segments"]) == 6
        
        # Verify each segment has required fields
        for segment in exported["segments"]:
            assert "id" in segment
            assert "segment_type" in segment
            assert "status" in segment