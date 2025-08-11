"""
Main API Client for communicating with the Itinerizer FastAPI backend
"""

import logging
from typing import Dict, List, Optional, Any
from urllib.parse import urljoin

import httpx
from httpx import HTTPStatusError, RequestError

from .exceptions import APIError, APIConnectionError, APIValidationError

logger = logging.getLogger(__name__)


class ItinerizerAPIClient:
    """
    Client for interacting with the Itinerizer REST API
    """
    
    def __init__(self, base_url: str = "http://localhost:8000", timeout: int = 30):
        """
        Initialize the API client
        
        Args:
            base_url: Base URL of the API server
            timeout: Request timeout in seconds
        """
        self.base_url = base_url.rstrip('/')
        self.timeout = timeout
        self.client = httpx.Client(timeout=timeout)
        logger.info(f"API Client initialized with base URL: {self.base_url}")
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
    
    def close(self):
        """Close the HTTP client"""
        self.client.close()
    
    def _make_request(self, method: str, endpoint: str, **kwargs) -> Dict[str, Any]:
        """
        Make an HTTP request to the API
        
        Args:
            method: HTTP method (GET, POST, PUT, DELETE, etc.)
            endpoint: API endpoint path
            **kwargs: Additional arguments to pass to httpx
            
        Returns:
            Response data as dictionary
            
        Raises:
            APIConnectionError: If connection fails
            APIValidationError: If validation fails (4xx errors)
            APIError: For other errors
        """
        url = urljoin(self.base_url, endpoint)
        
        try:
            response = self.client.request(method, url, **kwargs)
            response.raise_for_status()
            
            # Parse JSON response
            data = response.json()
            
            # Check for API-level success/failure
            if isinstance(data, dict) and 'success' in data:
                if not data['success']:
                    error_msg = data.get('message', 'API request failed')
                    errors = data.get('errors', [])
                    raise APIValidationError(error_msg, errors=errors)
            
            return data
            
        except RequestError as e:
            logger.error(f"Connection error: {e}")
            raise APIConnectionError(f"Failed to connect to API: {str(e)}")
        
        except HTTPStatusError as e:
            if 400 <= e.response.status_code < 500:
                # Client error - likely validation issue
                try:
                    error_data = e.response.json()
                    message = error_data.get('detail', str(e))
                    errors = error_data.get('errors', [])
                    raise APIValidationError(message, errors=errors)
                except:
                    raise APIValidationError(f"Validation error: {e.response.status_code}")
            else:
                # Server error
                logger.error(f"Server error: {e}")
                raise APIError(f"Server error: {e.response.status_code}")
        
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            raise APIError(f"Unexpected error: {str(e)}")
    
    # ============== Itinerary Methods ==============
    
    def get_itineraries(self, 
                       limit: int = 20,
                       offset: int = 0,
                       status: Optional[str] = None,
                       trip_type: Optional[str] = None,
                       summary_only: bool = True) -> Dict[str, Any]:
        """
        Fetch list of itineraries
        
        Args:
            limit: Number of items to return
            offset: Number of items to skip
            status: Filter by status
            trip_type: Filter by trip type
            summary_only: Return summaries instead of full objects
            
        Returns:
            API response with itineraries
        """
        params = {
            'limit': limit,
            'offset': offset,
            'summary_only': summary_only
        }
        
        if status:
            params['status'] = status
        if trip_type:
            params['trip_type'] = trip_type
        
        return self._make_request('GET', '/api/v1/itineraries', params=params)
    
    def get_itinerary(self, itinerary_id: str) -> Dict[str, Any]:
        """
        Get a specific itinerary by ID
        
        Args:
            itinerary_id: UUID of the itinerary
            
        Returns:
            Itinerary data
        """
        return self._make_request('GET', f'/api/v1/itineraries/{itinerary_id}')
    
    def create_itinerary(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a new itinerary
        
        Args:
            data: Itinerary data
            
        Returns:
            Created itinerary
        """
        return self._make_request('POST', '/api/v1/itineraries', json=data)
    
    def update_itinerary(self, itinerary_id: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Update an existing itinerary
        
        Args:
            itinerary_id: UUID of the itinerary
            data: Updated itinerary data
            
        Returns:
            Updated itinerary
        """
        return self._make_request('PUT', f'/api/v1/itineraries/{itinerary_id}', json=data)
    
    def patch_itinerary(self, itinerary_id: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Partially update an itinerary
        
        Args:
            itinerary_id: UUID of the itinerary
            data: Fields to update
            
        Returns:
            Updated itinerary
        """
        return self._make_request('PATCH', f'/api/v1/itineraries/{itinerary_id}', json=data)
    
    def delete_itinerary(self, itinerary_id: str) -> Dict[str, Any]:
        """
        Delete an itinerary
        
        Args:
            itinerary_id: UUID of the itinerary
            
        Returns:
            Deletion confirmation
        """
        return self._make_request('DELETE', f'/api/v1/itineraries/{itinerary_id}')
    
    # ============== Segment Methods ==============
    
    def get_segments(self, itinerary_id: str, 
                    segment_type: Optional[str] = None,
                    status: Optional[str] = None) -> Dict[str, Any]:
        """
        Get segments for an itinerary
        
        Args:
            itinerary_id: UUID of the itinerary
            segment_type: Filter by segment type
            status: Filter by status
            
        Returns:
            List of segments
        """
        params = {}
        if segment_type:
            params['segment_type'] = segment_type
        if status:
            params['status'] = status
        
        return self._make_request('GET', f'/api/v1/itineraries/{itinerary_id}/segments', 
                                params=params)
    
    def add_segment(self, itinerary_id: str, segment_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Add a segment to an itinerary
        
        Args:
            itinerary_id: UUID of the itinerary
            segment_data: Segment data
            
        Returns:
            Created segment
        """
        return self._make_request('POST', f'/api/v1/itineraries/{itinerary_id}/segments',
                                json=segment_data)
    
    def update_segment(self, itinerary_id: str, segment_id: str, 
                      segment_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Update a segment
        
        Args:
            itinerary_id: UUID of the itinerary
            segment_id: UUID of the segment
            segment_data: Updated segment data
            
        Returns:
            Updated segment
        """
        return self._make_request('PUT', 
                                f'/api/v1/itineraries/{itinerary_id}/segments/{segment_id}',
                                json=segment_data)
    
    def delete_segment(self, itinerary_id: str, segment_id: str) -> Dict[str, Any]:
        """
        Delete a segment
        
        Args:
            itinerary_id: UUID of the itinerary
            segment_id: UUID of the segment
            
        Returns:
            Deletion confirmation
        """
        return self._make_request('DELETE',
                                f'/api/v1/itineraries/{itinerary_id}/segments/{segment_id}')
    
    # ============== Traveler Methods ==============
    
    def get_travelers(self, itinerary_id: str) -> Dict[str, Any]:
        """
        Get travelers for an itinerary
        
        Args:
            itinerary_id: UUID of the itinerary
            
        Returns:
            List of travelers
        """
        return self._make_request('GET', f'/api/v1/itineraries/{itinerary_id}/travelers')
    
    def add_traveler(self, itinerary_id: str, traveler_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Add a traveler to an itinerary
        
        Args:
            itinerary_id: UUID of the itinerary
            traveler_data: Traveler data
            
        Returns:
            Created traveler
        """
        return self._make_request('POST', f'/api/v1/itineraries/{itinerary_id}/travelers',
                                json=traveler_data)
    
    def update_traveler(self, itinerary_id: str, traveler_id: str,
                       traveler_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Update a traveler
        
        Args:
            itinerary_id: UUID of the itinerary
            traveler_id: UUID of the traveler
            traveler_data: Updated traveler data
            
        Returns:
            Updated traveler
        """
        return self._make_request('PATCH',
                                f'/api/v1/itineraries/{itinerary_id}/travelers/{traveler_id}',
                                json=traveler_data)
    
    def remove_traveler(self, itinerary_id: str, traveler_id: str) -> Dict[str, Any]:
        """
        Remove a traveler from an itinerary
        
        Args:
            itinerary_id: UUID of the itinerary
            traveler_id: UUID of the traveler
            
        Returns:
            Removal confirmation
        """
        return self._make_request('DELETE',
                                f'/api/v1/itineraries/{itinerary_id}/travelers/{traveler_id}')
    
    # ============== Analytics Methods ==============
    
    def get_itinerary_analytics(self, itinerary_id: str) -> Dict[str, Any]:
        """
        Get analytics for a specific itinerary
        
        Args:
            itinerary_id: UUID of the itinerary
            
        Returns:
            Analytics data
        """
        return self._make_request('GET', f'/api/v1/itineraries/{itinerary_id}/analytics')
    
    def get_system_analytics(self) -> Dict[str, Any]:
        """
        Get system-wide analytics
        
        Returns:
            System analytics data
        """
        return self._make_request('GET', '/api/v1/analytics/summary')
    
    # ============== Validation Methods ==============
    
    def validate_itinerary(self, itinerary_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate an itinerary without saving
        
        Args:
            itinerary_data: Itinerary data to validate
            
        Returns:
            Validation results
        """
        return self._make_request('POST', '/api/v1/validate', json=itinerary_data)
    
    # ============== Export Methods ==============
    
    def export_itinerary(self, itinerary_id: str, 
                        format: str = 'json') -> Dict[str, Any]:
        """
        Export an itinerary in various formats
        
        Args:
            itinerary_id: UUID of the itinerary
            format: Export format (json, summary, timeline)
            
        Returns:
            Exported data
        """
        return self._make_request('GET', f'/api/v1/itineraries/{itinerary_id}/export',
                                params={'format': format})
    
    # ============== NLP Parsing Methods ==============
    
    def parse_itinerary_text(self, text: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Parse natural language text into structured itinerary data
        
        Args:
            text: Natural language description of itinerary
            context: Optional context for parsing
            
        Returns:
            Parsed itinerary data
        """
        payload = {
            'text': text,
            'context': context or {}
        }
        return self._make_request('POST', '/api/v1/nlp/parse', json=payload)
    
    def enhance_itinerary_with_ai(self, itinerary_id: str) -> Dict[str, Any]:
        """
        Get AI suggestions to enhance an existing itinerary
        
        Args:
            itinerary_id: UUID of the itinerary
            
        Returns:
            Enhancement suggestions
        """
        return self._make_request('POST', f'/api/v1/itineraries/{itinerary_id}/enhance')
    
    def parse_and_add_segments(self, itinerary_id: str, text: str) -> Dict[str, Any]:
        """
        Parse text and add new segments to existing itinerary
        
        Args:
            itinerary_id: UUID of the itinerary
            text: Natural language description of new segments
            
        Returns:
            Updated itinerary
        """
        payload = {'text': text}
        return self._make_request('POST', f'/api/v1/itineraries/{itinerary_id}/nlp/add-segments', 
                                json=payload)
    
    # ============== Health Check ==============
    
    def health_check(self) -> Dict[str, Any]:
        """
        Check API health status
        
        Returns:
            Health status
        """
        return self._make_request('GET', '/health')
    
    def get_api_info(self) -> Dict[str, Any]:
        """
        Get API information
        
        Returns:
            API info
        """
        return self._make_request('GET', '/')