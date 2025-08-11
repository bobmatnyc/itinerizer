"""
Edge case and error handling tests.
"""

import pytest
import json
from datetime import date, datetime, timedelta
from decimal import Decimal
from uuid import uuid4
from fastapi.testclient import TestClient
from tests.factories.test_data_factories import (
    ItineraryFactory,
    TravelerFactory,
    SegmentFactory,
    ScenarioFactory
)


class TestEdgeCases:
    """Test suite for edge cases and boundary conditions."""
    
    def test_maximum_segments_per_itinerary(self, client: TestClient, created_itinerary):
        """Test adding maximum number of segments to an itinerary."""
        itinerary_id = created_itinerary["id"]
        
        # Add many segments (test system limits)
        for i in range(100):
            segment_data = SegmentFactory.create_custom(
                days_from_now=30 + i,
                title=f"Segment {i}"
            )
            response = client.post(
                f"/api/v1/itineraries/{itinerary_id}/segments",
                json=segment_data
            )
            assert response.status_code == 201
        
        # Verify all segments were added
        response = client.get(f"/api/v1/itineraries/{itinerary_id}/segments")
        segments = response.json()["data"]
        assert len(segments) == 100
    
    def test_maximum_travelers_per_itinerary(self, client: TestClient, created_itinerary):
        """Test adding maximum number of travelers to an itinerary."""
        itinerary_id = created_itinerary["id"]
        
        # Add many travelers
        for i in range(50):
            traveler_data = TravelerFactory.create_adult(
                first_name=f"Traveler{i}",
                email=f"traveler{i}@example.com"
            )
            response = client.post(
                f"/api/v1/itineraries/{itinerary_id}/travelers",
                json=traveler_data
            )
            assert response.status_code == 201
        
        # Verify all travelers were added
        response = client.get(f"/api/v1/itineraries/{itinerary_id}/travelers")
        travelers = response.json()["data"]
        assert len(travelers) == 50
    
    def test_very_long_strings(self, client: TestClient):
        """Test handling of very long string inputs."""
        # Create itinerary with very long title and description
        long_string = "A" * 10000
        itinerary_data = {
            "title": long_string[:1000],  # Limit to reasonable length
            "description": long_string,
            "status": "DRAFT",
            "start_date": (date.today() + timedelta(days=30)).isoformat(),
            "end_date": (date.today() + timedelta(days=35)).isoformat()
        }
        
        response = client.post("/api/v1/itineraries", json=itinerary_data)
        # Should either accept or reject based on validation rules
        assert response.status_code in [201, 422]
    
    def test_unicode_and_special_characters(self, client: TestClient):
        """Test handling of Unicode and special characters."""
        itinerary_data = {
            "title": "东京旅行 🗾 ✈️ Tokyo Trip",
            "description": "Unicode test: 你好世界 مرحبا بالعالم Здравствуй мир",
            "status": "DRAFT",
            "start_date": (date.today() + timedelta(days=30)).isoformat(),
            "end_date": (date.today() + timedelta(days=35)).isoformat(),
            "tags": ["日本", "🇯🇵", "東京"]
        }
        
        response = client.post("/api/v1/itineraries", json=itinerary_data)
        assert response.status_code == 201
        
        # Verify Unicode is preserved
        itinerary = response.json()["data"]
        assert "東京" in itinerary["title"]
        assert "🗾" in itinerary["title"]
    
    def test_extreme_dates(self, client: TestClient):
        """Test handling of extreme date values."""
        # Far future dates
        future_data = {
            "title": "Far Future Trip",
            "status": "DRAFT",
            "start_date": "2099-12-31",
            "end_date": "2100-01-05"
        }
        
        response = client.post("/api/v1/itineraries", json=future_data)
        assert response.status_code in [201, 422]
        
        # Very old dates
        past_data = {
            "title": "Past Trip",
            "status": "COMPLETED",
            "start_date": "1990-01-01",
            "end_date": "1990-01-10"
        }
        
        response = client.post("/api/v1/itineraries", json=past_data)
        assert response.status_code in [201, 422]
    
    def test_precision_in_monetary_values(self, client: TestClient, created_itinerary):
        """Test precision handling in monetary values."""
        itinerary_id = created_itinerary["id"]
        
        # Test various decimal precisions
        prices = [
            {"amount": "0.01", "currency": "USD"},      # Minimum
            {"amount": "0.99", "currency": "USD"},      # Cents
            {"amount": "1234.56", "currency": "USD"},   # Normal
            {"amount": "99999.99", "currency": "USD"},  # Large
            {"amount": "1.234", "currency": "USD"},     # Extra precision
        ]
        
        for i, price in enumerate(prices):
            segment_data = SegmentFactory.create_custom(days_from_now=30 + i)
            segment_data["price"] = price
            
            response = client.post(
                f"/api/v1/itineraries/{itinerary_id}/segments",
                json=segment_data
            )
            
            if response.status_code == 201:
                segment = response.json()["data"]
                # Verify precision is handled correctly
                assert "price" in segment
                assert segment["price"]["currency"] == "USD"
    
    def test_null_and_empty_values(self, client: TestClient, created_itinerary):
        """Test handling of null and empty values in optional fields."""
        itinerary_id = created_itinerary["id"]
        
        # Segment with minimal required fields only
        minimal_segment = {
            "segment_type": "CUSTOM",
            "status": "TENTATIVE",
            "start_datetime": (datetime.now() + timedelta(days=30)).isoformat(),
            "end_datetime": (datetime.now() + timedelta(days=30, hours=2)).isoformat(),
            "title": "Minimal Segment",
            "description": "",  # Empty string
            "notes": None,  # Null value
            "metadata": {}  # Empty object
        }
        
        response = client.post(
            f"/api/v1/itineraries/{itinerary_id}/segments",
            json=minimal_segment
        )
        assert response.status_code == 201
    
    def test_concurrent_modifications(self, client: TestClient, created_itinerary):
        """Test handling of concurrent modifications."""
        itinerary_id = created_itinerary["id"]
        
        # Get current state
        response = client.get(f"/api/v1/itineraries/{itinerary_id}")
        original = response.json()["data"]
        
        # Simulate concurrent updates
        update1 = {"title": "Update 1"}
        update2 = {"title": "Update 2"}
        
        # Both updates should succeed (last write wins)
        # or implement optimistic locking
        response1 = client.patch(f"/api/v1/itineraries/{itinerary_id}", json=update1)
        response2 = client.patch(f"/api/v1/itineraries/{itinerary_id}", json=update2)
        
        assert response1.status_code == 200
        assert response2.status_code == 200
        
        # Final state should reflect last update
        response = client.get(f"/api/v1/itineraries/{itinerary_id}")
        final = response.json()["data"]
        assert final["title"] == "Update 2"


class TestErrorRecovery:
    """Test suite for error recovery and resilience."""
    
    def test_malformed_json_request(self, client: TestClient):
        """Test handling of malformed JSON requests."""
        # Send invalid JSON
        response = client.post(
            "/api/v1/itineraries",
            data='{"title": "Test", "invalid json}',
            headers={"Content-Type": "application/json"}
        )
        assert response.status_code == 422
    
    def test_missing_content_type_header(self, client: TestClient):
        """Test handling of missing content-type header."""
        data = {"title": "Test", "status": "DRAFT"}
        response = client.post(
            "/api/v1/itineraries",
            data=json.dumps(data)
            # No Content-Type header
        )
        assert response.status_code in [415, 422]
    
    def test_invalid_uuid_format(self, client: TestClient):
        """Test handling of invalid UUID formats."""
        invalid_uuids = [
            "not-a-uuid",
            "12345",
            "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
            ""
        ]
        
        for invalid_id in invalid_uuids:
            response = client.get(f"/api/v1/itineraries/{invalid_id}")
            assert response.status_code in [404, 422]
    
    def test_sql_injection_attempts(self, client: TestClient):
        """Test protection against SQL injection attempts."""
        # Even though we're using JSON storage, test injection protection
        injection_attempts = [
            "'; DROP TABLE itineraries; --",
            "1 OR 1=1",
            "<script>alert('XSS')</script>",
            "../../../etc/passwd"
        ]
        
        for attempt in injection_attempts:
            data = {
                "title": attempt,
                "description": attempt,
                "status": "DRAFT",
                "start_date": (date.today() + timedelta(days=30)).isoformat(),
                "end_date": (date.today() + timedelta(days=35)).isoformat()
            }
            
            response = client.post("/api/v1/itineraries", json=data)
            # Should either sanitize or accept as regular string
            assert response.status_code in [201, 422]
    
    def test_xss_prevention(self, client: TestClient):
        """Test XSS prevention in stored data."""
        xss_attempts = [
            "<script>alert('XSS')</script>",
            "javascript:alert('XSS')",
            "<img src=x onerror=alert('XSS')>",
            "<iframe src='javascript:alert(\"XSS\")'>"
        ]
        
        for attempt in xss_attempts:
            data = {
                "title": attempt,
                "description": "XSS test",
                "status": "DRAFT",
                "start_date": (date.today() + timedelta(days=30)).isoformat(),
                "end_date": (date.today() + timedelta(days=35)).isoformat()
            }
            
            response = client.post("/api/v1/itineraries", json=data)
            
            if response.status_code == 201:
                # Verify the script tags are escaped or stripped
                itinerary = response.json()["data"]
                assert "<script>" not in itinerary["title"] or \
                       "&lt;script&gt;" in itinerary["title"]
    
    def test_rate_limiting_simulation(self, client: TestClient):
        """Test system behavior under high request rate."""
        # Send many requests rapidly
        responses = []
        for _ in range(100):
            response = client.get("/api/v1/itineraries")
            responses.append(response.status_code)
        
        # All should succeed (no rate limiting implemented)
        # or some should be rate limited (429)
        success_count = sum(1 for code in responses if code == 200)
        assert success_count > 0
    
    def test_partial_failure_handling(self, client: TestClient, created_itinerary):
        """Test handling of partial failures in batch operations."""
        itinerary_id = created_itinerary["id"]
        
        # Mix of valid and invalid segments
        segments = [
            SegmentFactory.create_flight(),  # Valid
            {"segment_type": "INVALID"},     # Invalid
            SegmentFactory.create_hotel(),   # Valid
        ]
        
        results = []
        for segment in segments:
            response = client.post(
                f"/api/v1/itineraries/{itinerary_id}/segments",
                json=segment
            )
            results.append(response.status_code)
        
        # Valid segments should succeed, invalid should fail
        assert results[0] == 201
        assert results[1] == 422
        assert results[2] == 201


class TestPerformance:
    """Test suite for performance and scalability."""
    
    def test_large_payload_handling(self, client: TestClient, created_itinerary):
        """Test handling of large payloads."""
        itinerary_id = created_itinerary["id"]
        
        # Create segment with large metadata
        large_metadata = {
            f"field_{i}": f"value_{i}" * 100
            for i in range(100)
        }
        
        segment_data = SegmentFactory.create_custom()
        segment_data["metadata"] = large_metadata
        
        response = client.post(
            f"/api/v1/itineraries/{itinerary_id}/segments",
            json=segment_data
        )
        
        # Should handle or reject gracefully
        assert response.status_code in [201, 413, 422]
    
    def test_pagination_performance(self, client: TestClient):
        """Test pagination with large result sets."""
        # Create many itineraries
        for i in range(50):
            data = ItineraryFactory.create_basic(
                title=f"Itinerary {i}",
                days_from_now=i
            )
            client.post("/api/v1/itineraries", json=data)
        
        # Test different page sizes
        page_sizes = [1, 10, 25, 50, 100]
        
        for size in page_sizes:
            response = client.get(f"/api/v1/itineraries?page_size={size}")
            assert response.status_code == 200
            data = response.json()
            assert len(data["data"]) <= size
    
    def test_deep_nesting_handling(self, client: TestClient):
        """Test handling of deeply nested data structures."""
        deeply_nested = {
            "title": "Test",
            "status": "DRAFT",
            "start_date": (date.today() + timedelta(days=30)).isoformat(),
            "end_date": (date.today() + timedelta(days=35)).isoformat(),
            "metadata": {
                "level1": {
                    "level2": {
                        "level3": {
                            "level4": {
                                "level5": {
                                    "deep": "value"
                                }
                            }
                        }
                    }
                }
            }
        }
        
        response = client.post("/api/v1/itineraries", json=deeply_nested)
        # Should handle or reject based on nesting limits
        assert response.status_code in [201, 422]