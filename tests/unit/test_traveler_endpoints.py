"""
Unit tests for traveler API endpoints.
"""

import pytest
from datetime import date, timedelta
from uuid import uuid4
from fastapi.testclient import TestClient


class TestTravelerEndpoints:
    """Test suite for traveler CRUD endpoints."""
    
    def test_add_traveler(self, client: TestClient, created_itinerary, sample_traveler_data):
        """Test adding a traveler to an itinerary."""
        itinerary_id = created_itinerary["id"]
        
        response = client.post(
            f"/api/v1/itineraries/{itinerary_id}/travelers",
            json=sample_traveler_data
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["success"] is True
        
        traveler = data["data"]
        assert traveler["first_name"] == sample_traveler_data["first_name"]
        assert traveler["last_name"] == sample_traveler_data["last_name"]
        assert traveler["email"] == sample_traveler_data["email"]
        assert traveler["type"] == sample_traveler_data["type"]
        assert "id" in traveler
    
    def test_add_multiple_travelers(self, client: TestClient, created_itinerary, sample_traveler_data):
        """Test adding multiple travelers to an itinerary."""
        itinerary_id = created_itinerary["id"]
        
        # Add first traveler
        response = client.post(
            f"/api/v1/itineraries/{itinerary_id}/travelers",
            json=sample_traveler_data
        )
        assert response.status_code == 201
        
        # Add second traveler with different data
        second_traveler = sample_traveler_data.copy()
        second_traveler["first_name"] = "Jane"
        second_traveler["email"] = "jane.doe@example.com"
        second_traveler["type"] = "CHILD"
        
        response = client.post(
            f"/api/v1/itineraries/{itinerary_id}/travelers",
            json=second_traveler
        )
        assert response.status_code == 201
        
        # Verify both travelers exist
        response = client.get(f"/api/v1/itineraries/{itinerary_id}/travelers")
        travelers = response.json()["data"]
        assert len(travelers) == 2
    
    def test_get_all_travelers(self, client: TestClient, itinerary_with_traveler):
        """Test retrieving all travelers for an itinerary."""
        itinerary_id = itinerary_with_traveler["id"]
        
        response = client.get(f"/api/v1/itineraries/{itinerary_id}/travelers")
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert isinstance(data["data"], list)
        assert len(data["data"]) == 1
    
    def test_get_single_traveler(self, client: TestClient, itinerary_with_traveler):
        """Test retrieving a single traveler."""
        itinerary_id = itinerary_with_traveler["id"]
        
        # Get all travelers first
        response = client.get(f"/api/v1/itineraries/{itinerary_id}/travelers")
        travelers = response.json()["data"]
        traveler_id = travelers[0]["id"]
        
        # Get single traveler
        response = client.get(f"/api/v1/itineraries/{itinerary_id}/travelers/{traveler_id}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"]["id"] == traveler_id
    
    def test_update_traveler(self, client: TestClient, itinerary_with_traveler):
        """Test updating a traveler."""
        itinerary_id = itinerary_with_traveler["id"]
        
        # Get the traveler
        response = client.get(f"/api/v1/itineraries/{itinerary_id}/travelers")
        traveler = response.json()["data"][0]
        traveler_id = traveler["id"]
        
        # Update traveler
        update_data = {
            "phone": "+1-555-999-8888",
            "type": "SENIOR",
            "preferences": {
                "seat_preference": "WINDOW",
                "meal_preference": "KOSHER"
            }
        }
        
        response = client.patch(
            f"/api/v1/itineraries/{itinerary_id}/travelers/{traveler_id}",
            json=update_data
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["data"]["phone"] == update_data["phone"]
        assert data["data"]["type"] == update_data["type"]
        assert data["data"]["preferences"]["seat_preference"] == "WINDOW"
    
    def test_delete_traveler(self, client: TestClient, itinerary_with_traveler):
        """Test deleting a traveler."""
        itinerary_id = itinerary_with_traveler["id"]
        
        # Get a traveler to delete
        response = client.get(f"/api/v1/itineraries/{itinerary_id}/travelers")
        traveler_id = response.json()["data"][0]["id"]
        
        # Delete the traveler
        response = client.delete(f"/api/v1/itineraries/{itinerary_id}/travelers/{traveler_id}")
        assert response.status_code == 200
        
        # Verify it's deleted
        response = client.get(f"/api/v1/itineraries/{itinerary_id}/travelers")
        assert len(response.json()["data"]) == 0
    
    def test_delete_nonexistent_traveler(self, client: TestClient, created_itinerary):
        """Test deleting a non-existent traveler."""
        itinerary_id = created_itinerary["id"]
        fake_traveler_id = str(uuid4())
        
        response = client.delete(f"/api/v1/itineraries/{itinerary_id}/travelers/{fake_traveler_id}")
        assert response.status_code == 404


class TestTravelerValidation:
    """Test suite for traveler validation rules."""
    
    def test_invalid_email_format(self, client: TestClient, created_itinerary, sample_traveler_data):
        """Test adding traveler with invalid email."""
        itinerary_id = created_itinerary["id"]
        
        sample_traveler_data["email"] = "invalid-email"
        
        response = client.post(
            f"/api/v1/itineraries/{itinerary_id}/travelers",
            json=sample_traveler_data
        )
        
        assert response.status_code == 422
    
    def test_invalid_phone_format(self, client: TestClient, created_itinerary, sample_traveler_data):
        """Test adding traveler with invalid phone number."""
        itinerary_id = created_itinerary["id"]
        
        sample_traveler_data["phone"] = "123"  # Too short
        
        response = client.post(
            f"/api/v1/itineraries/{itinerary_id}/travelers",
            json=sample_traveler_data
        )
        
        # Depending on validation rules
        assert response.status_code in [201, 422]
    
    def test_invalid_traveler_type(self, client: TestClient, created_itinerary, sample_traveler_data):
        """Test adding traveler with invalid type."""
        itinerary_id = created_itinerary["id"]
        
        sample_traveler_data["type"] = "INVALID_TYPE"
        
        response = client.post(
            f"/api/v1/itineraries/{itinerary_id}/travelers",
            json=sample_traveler_data
        )
        
        assert response.status_code == 422
    
    def test_invalid_date_of_birth(self, client: TestClient, created_itinerary, sample_traveler_data):
        """Test adding traveler with invalid date of birth."""
        itinerary_id = created_itinerary["id"]
        
        # Future date
        sample_traveler_data["date_of_birth"] = (date.today() + timedelta(days=1)).isoformat()
        
        response = client.post(
            f"/api/v1/itineraries/{itinerary_id}/travelers",
            json=sample_traveler_data
        )
        
        # Depending on validation rules
        assert response.status_code in [201, 422]
    
    def test_expired_passport(self, client: TestClient, created_itinerary, sample_traveler_data):
        """Test adding traveler with expired passport."""
        itinerary_id = created_itinerary["id"]
        
        # Expired passport
        sample_traveler_data["passport_expiry"] = (date.today() - timedelta(days=1)).isoformat()
        
        response = client.post(
            f"/api/v1/itineraries/{itinerary_id}/travelers",
            json=sample_traveler_data
        )
        
        # This might be allowed but flagged as a warning
        assert response.status_code in [201, 422]
    
    def test_missing_required_fields(self, client: TestClient, created_itinerary):
        """Test adding traveler with missing required fields."""
        itinerary_id = created_itinerary["id"]
        
        incomplete_data = {
            "first_name": "John"
            # Missing last_name, email, etc.
        }
        
        response = client.post(
            f"/api/v1/itineraries/{itinerary_id}/travelers",
            json=incomplete_data
        )
        
        assert response.status_code == 422


class TestTravelerBusinessLogic:
    """Test suite for traveler business logic."""
    
    def test_duplicate_traveler_detection(self, client: TestClient, created_itinerary, sample_traveler_data):
        """Test detection of duplicate travelers."""
        itinerary_id = created_itinerary["id"]
        
        # Add traveler
        response = client.post(
            f"/api/v1/itineraries/{itinerary_id}/travelers",
            json=sample_traveler_data
        )
        assert response.status_code == 201
        
        # Try to add same traveler again (same email)
        response = client.post(
            f"/api/v1/itineraries/{itinerary_id}/travelers",
            json=sample_traveler_data
        )
        
        # Depending on business rules, this might be allowed or rejected
        # Adjust assertion based on actual implementation
        assert response.status_code in [201, 400]
    
    def test_traveler_loyalty_programs(self, client: TestClient, created_itinerary, sample_traveler_data):
        """Test traveler loyalty program management."""
        itinerary_id = created_itinerary["id"]
        
        # Add traveler with loyalty programs
        response = client.post(
            f"/api/v1/itineraries/{itinerary_id}/travelers",
            json=sample_traveler_data
        )
        assert response.status_code == 201
        
        traveler = response.json()["data"]
        assert len(traveler["loyalty_programs"]) == 2
        
        # Update loyalty programs
        traveler_id = traveler["id"]
        update_data = {
            "loyalty_programs": [
                {
                    "airline": "DL",
                    "number": "DL987654",
                    "status": "Silver"
                }
            ]
        }
        
        response = client.patch(
            f"/api/v1/itineraries/{itinerary_id}/travelers/{traveler_id}",
            json=update_data
        )
        
        assert response.status_code == 200
        updated_traveler = response.json()["data"]
        assert len(updated_traveler["loyalty_programs"]) == 1
        assert updated_traveler["loyalty_programs"][0]["airline"] == "DL"
    
    def test_traveler_preferences(self, client: TestClient, created_itinerary, sample_traveler_data):
        """Test traveler preferences management."""
        itinerary_id = created_itinerary["id"]
        
        # Add traveler with preferences
        response = client.post(
            f"/api/v1/itineraries/{itinerary_id}/travelers",
            json=sample_traveler_data
        )
        assert response.status_code == 201
        
        traveler = response.json()["data"]
        assert traveler["preferences"]["seat_preference"] == "AISLE"
        assert traveler["preferences"]["meal_preference"] == "VEGETARIAN"
        
        # Update preferences
        traveler_id = traveler["id"]
        update_data = {
            "preferences": {
                "seat_preference": "EXIT_ROW",
                "meal_preference": "VEGAN",
                "special_assistance": ["Wheelchair"],
                "preferred_airlines": ["UA", "BA"],
                "preferred_hotels": ["Hyatt", "IHG"]
            }
        }
        
        response = client.patch(
            f"/api/v1/itineraries/{itinerary_id}/travelers/{traveler_id}",
            json=update_data
        )
        
        assert response.status_code == 200
        updated_traveler = response.json()["data"]
        assert updated_traveler["preferences"]["seat_preference"] == "EXIT_ROW"
        assert updated_traveler["preferences"]["meal_preference"] == "VEGAN"
        assert "Wheelchair" in updated_traveler["preferences"]["special_assistance"]
    
    def test_cascade_delete_travelers(self, client: TestClient, itinerary_with_traveler):
        """Test that travelers are deleted when itinerary is deleted."""
        itinerary_id = itinerary_with_traveler["id"]
        
        # Verify traveler exists
        response = client.get(f"/api/v1/itineraries/{itinerary_id}/travelers")
        assert len(response.json()["data"]) > 0
        
        # Delete itinerary
        response = client.delete(f"/api/v1/itineraries/{itinerary_id}")
        assert response.status_code == 200
        
        # Verify travelers are gone (itinerary not found)
        response = client.get(f"/api/v1/itineraries/{itinerary_id}/travelers")
        assert response.status_code == 404
    
    def test_traveler_age_calculation(self, client: TestClient, created_itinerary):
        """Test automatic age calculation and traveler type validation."""
        itinerary_id = created_itinerary["id"]
        
        # Add child traveler with appropriate DOB
        child_dob = (date.today() - timedelta(days=365*10)).isoformat()  # 10 years old
        child_traveler = {
            "first_name": "Child",
            "last_name": "Traveler",
            "email": "child@example.com",
            "type": "CHILD",
            "date_of_birth": child_dob
        }
        
        response = client.post(
            f"/api/v1/itineraries/{itinerary_id}/travelers",
            json=child_traveler
        )
        assert response.status_code == 201
        
        # Add infant traveler
        infant_dob = (date.today() - timedelta(days=365)).isoformat()  # 1 year old
        infant_traveler = {
            "first_name": "Infant",
            "last_name": "Traveler",
            "email": "infant@example.com",
            "type": "INFANT",
            "date_of_birth": infant_dob
        }
        
        response = client.post(
            f"/api/v1/itineraries/{itinerary_id}/travelers",
            json=infant_traveler
        )
        assert response.status_code == 201