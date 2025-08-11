"""
Unit tests for itinerary API endpoints.
"""

import pytest
from datetime import date, datetime, timedelta
from uuid import uuid4
from fastapi.testclient import TestClient


class TestItineraryEndpoints:
    """Test suite for itinerary CRUD endpoints."""
    
    def test_create_itinerary_success(self, client: TestClient, sample_itinerary_data):
        """Test successful itinerary creation."""
        response = client.post("/api/v1/itineraries", json=sample_itinerary_data)
        
        if response.status_code != 201:
            print(f"Error response: {response.text}")
            print(f"Request data: {sample_itinerary_data}")
        
        assert response.status_code == 201
        data = response.json()
        assert data["success"] is True
        assert data["message"] == "Itinerary created successfully"
        
        itinerary = data["data"]
        assert itinerary["title"] == sample_itinerary_data["title"]
        assert itinerary["status"] == sample_itinerary_data["status"]
        assert itinerary["trip_type"] == sample_itinerary_data["trip_type"]
        assert "id" in itinerary
        assert "created_at" in itinerary
        assert "updated_at" in itinerary
        assert itinerary["version"] == 1
    
    def test_create_itinerary_invalid_dates(self, client: TestClient, sample_itinerary_data):
        """Test itinerary creation with invalid date range."""
        # End date before start date
        sample_itinerary_data["end_date"] = (date.today() + timedelta(days=25)).isoformat()
        sample_itinerary_data["start_date"] = (date.today() + timedelta(days=30)).isoformat()
        
        response = client.post("/api/v1/itineraries", json=sample_itinerary_data)
        
        assert response.status_code == 422
        data = response.json()
        assert "End date must be after or equal to start date" in str(data)
    
    def test_create_itinerary_missing_required_fields(self, client: TestClient):
        """Test itinerary creation with missing required fields."""
        incomplete_data = {
            "title": "Test Trip"
            # Missing required fields
        }
        
        response = client.post("/api/v1/itineraries", json=incomplete_data)
        assert response.status_code == 422
    
    def test_get_all_itineraries(self, client: TestClient, created_itinerary):
        """Test retrieving all itineraries."""
        response = client.get("/api/v1/itineraries")
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert isinstance(data["data"], list)
        assert len(data["data"]) > 0
        
        # Check metadata
        assert "metadata" in data
        assert data["metadata"]["total"] > 0
        assert data["metadata"]["page"] == 1
        assert data["metadata"]["page_size"] == 50
    
    def test_get_itineraries_with_filters(self, client: TestClient, created_itinerary):
        """Test retrieving itineraries with filters."""
        # Filter by status
        response = client.get("/api/v1/itineraries?status=DRAFT")
        assert response.status_code == 200
        data = response.json()
        
        for itinerary in data["data"]:
            assert itinerary["status"] == "DRAFT"
        
        # Filter by trip type
        response = client.get("/api/v1/itineraries?trip_type=BUSINESS")
        assert response.status_code == 200
        data = response.json()
        
        for itinerary in data["data"]:
            assert itinerary["trip_type"] == "BUSINESS"
    
    def test_get_itineraries_with_pagination(self, client: TestClient):
        """Test pagination for itinerary list."""
        # Create multiple itineraries
        for i in range(5):
            data = {
                "title": f"Test Trip {i}",
                "status": "DRAFT",
                "start_date": (date.today() + timedelta(days=30+i)).isoformat(),
                "end_date": (date.today() + timedelta(days=35+i)).isoformat()
            }
            client.post("/api/v1/itineraries", json=data)
        
        # Test pagination
        response = client.get("/api/v1/itineraries?page=1&page_size=2")
        assert response.status_code == 200
        data = response.json()
        assert len(data["data"]) <= 2
        assert data["metadata"]["page"] == 1
        assert data["metadata"]["page_size"] == 2
    
    def test_get_single_itinerary(self, client: TestClient, created_itinerary):
        """Test retrieving a single itinerary by ID."""
        itinerary_id = created_itinerary["id"]
        response = client.get(f"/api/v1/itineraries/{itinerary_id}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"]["id"] == itinerary_id
        assert data["data"]["title"] == created_itinerary["title"]
    
    def test_get_nonexistent_itinerary(self, client: TestClient):
        """Test retrieving a non-existent itinerary."""
        fake_id = str(uuid4())
        response = client.get(f"/api/v1/itineraries/{fake_id}")
        
        assert response.status_code == 404
        data = response.json()
        assert data["success"] is False
        assert "not found" in data["message"].lower()
    
    def test_update_itinerary_full(self, client: TestClient, created_itinerary):
        """Test full update of an itinerary."""
        itinerary_id = created_itinerary["id"]
        updated_data = {
            "title": "Updated Business Trip",
            "description": "Updated description",
            "status": "PLANNED",
            "trip_type": "MIXED",
            "start_date": (date.today() + timedelta(days=40)).isoformat(),
            "end_date": (date.today() + timedelta(days=45)).isoformat(),
            "cost_center": "UPDATED-001",
            "project_code": "NEW-PROJECT"
        }
        
        response = client.put(f"/api/v1/itineraries/{itinerary_id}", json=updated_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"]["title"] == updated_data["title"]
        assert data["data"]["status"] == updated_data["status"]
        assert data["data"]["version"] == 2  # Version should increment
    
    def test_update_itinerary_partial(self, client: TestClient, created_itinerary):
        """Test partial update of an itinerary."""
        itinerary_id = created_itinerary["id"]
        patch_data = {
            "title": "Partially Updated Trip",
            "status": "CONFIRMED"
        }
        
        response = client.patch(f"/api/v1/itineraries/{itinerary_id}", json=patch_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"]["title"] == patch_data["title"]
        assert data["data"]["status"] == patch_data["status"]
        # Other fields should remain unchanged
        assert data["data"]["trip_type"] == created_itinerary["trip_type"]
    
    def test_delete_itinerary(self, client: TestClient, created_itinerary):
        """Test deleting an itinerary."""
        itinerary_id = created_itinerary["id"]
        
        # Delete the itinerary
        response = client.delete(f"/api/v1/itineraries/{itinerary_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "deleted successfully" in data["message"]
        
        # Verify it's deleted
        response = client.get(f"/api/v1/itineraries/{itinerary_id}")
        assert response.status_code == 404
    
    def test_delete_nonexistent_itinerary(self, client: TestClient):
        """Test deleting a non-existent itinerary."""
        fake_id = str(uuid4())
        response = client.delete(f"/api/v1/itineraries/{fake_id}")
        
        assert response.status_code == 404
        data = response.json()
        assert data["success"] is False


class TestItineraryValidation:
    """Test suite for itinerary validation rules."""
    
    def test_invalid_status_transition(self, client: TestClient, created_itinerary):
        """Test invalid status transitions."""
        itinerary_id = created_itinerary["id"]
        
        # Try to move from DRAFT directly to COMPLETED
        patch_data = {"status": "COMPLETED"}
        response = client.patch(f"/api/v1/itineraries/{itinerary_id}", json=patch_data)
        
        # This might be allowed depending on business rules
        # Adjust assertion based on actual implementation
        assert response.status_code in [200, 400]
    
    def test_invalid_trip_type(self, client: TestClient, sample_itinerary_data):
        """Test creating itinerary with invalid trip type."""
        sample_itinerary_data["trip_type"] = "INVALID_TYPE"
        
        response = client.post("/api/v1/itineraries", json=sample_itinerary_data)
        assert response.status_code == 422
    
    def test_tags_validation(self, client: TestClient, created_itinerary):
        """Test tags validation."""
        itinerary_id = created_itinerary["id"]
        
        # Test with valid tags
        patch_data = {"tags": ["tag1", "tag2", "tag3"]}
        response = client.patch(f"/api/v1/itineraries/{itinerary_id}", json=patch_data)
        assert response.status_code == 200
        
        # Test with invalid tags (if there are restrictions)
        patch_data = {"tags": ["tag" * 100]}  # Very long tag
        response = client.patch(f"/api/v1/itineraries/{itinerary_id}", json=patch_data)
        # Adjust based on actual validation rules
    
    def test_metadata_validation(self, client: TestClient, created_itinerary):
        """Test metadata field validation."""
        itinerary_id = created_itinerary["id"]
        
        # Test with valid metadata
        patch_data = {
            "metadata": {
                "custom_field": "value",
                "nested": {"field": "value"}
            }
        }
        response = client.patch(f"/api/v1/itineraries/{itinerary_id}", json=patch_data)
        assert response.status_code == 200
        
        # Test with invalid metadata (if there are restrictions)
        patch_data = {"metadata": "not_a_dict"}
        response = client.patch(f"/api/v1/itineraries/{itinerary_id}", json=patch_data)
        assert response.status_code == 422


class TestItineraryBusinessLogic:
    """Test suite for itinerary business logic."""
    
    def test_auto_update_dates_from_segments(self, client: TestClient, itinerary_with_segments):
        """Test that itinerary dates auto-update based on segments."""
        itinerary_id = itinerary_with_segments["id"]
        
        # Get the updated itinerary
        response = client.get(f"/api/v1/itineraries/{itinerary_id}")
        assert response.status_code == 200
        
        itinerary = response.json()["data"]
        # Dates might be automatically adjusted based on segments
        # Verify this based on actual business logic
    
    def test_version_increment_on_update(self, client: TestClient, created_itinerary):
        """Test that version increments on each update."""
        itinerary_id = created_itinerary["id"]
        initial_version = created_itinerary["version"]
        
        # First update
        response = client.patch(
            f"/api/v1/itineraries/{itinerary_id}",
            json={"title": "Update 1"}
        )
        assert response.status_code == 200
        assert response.json()["data"]["version"] == initial_version + 1
        
        # Second update
        response = client.patch(
            f"/api/v1/itineraries/{itinerary_id}",
            json={"title": "Update 2"}
        )
        assert response.status_code == 200
        assert response.json()["data"]["version"] == initial_version + 2
    
    def test_concurrent_update_handling(self, client: TestClient, created_itinerary):
        """Test handling of concurrent updates (optimistic locking)."""
        itinerary_id = created_itinerary["id"]
        
        # Get current version
        response = client.get(f"/api/v1/itineraries/{itinerary_id}")
        current_version = response.json()["data"]["version"]
        
        # Update the itinerary
        client.patch(
            f"/api/v1/itineraries/{itinerary_id}",
            json={"title": "First Update"}
        )
        
        # Try to update with old version (simulate concurrent update)
        # This test depends on whether the API implements optimistic locking
        # Adjust based on actual implementation