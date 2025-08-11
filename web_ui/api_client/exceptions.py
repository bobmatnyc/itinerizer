"""
Custom exceptions for API client
"""

from typing import List, Dict, Any, Optional


class APIError(Exception):
    """Base exception for API errors"""
    
    def __init__(self, message: str, status_code: Optional[int] = None):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


class APIConnectionError(APIError):
    """Raised when connection to API fails"""
    pass


class APIValidationError(APIError):
    """Raised when API validation fails"""
    
    def __init__(self, message: str, errors: Optional[List[Dict[str, Any]]] = None):
        super().__init__(message)
        self.errors = errors or []
    
    def get_field_errors(self) -> Dict[str, List[str]]:
        """
        Get validation errors organized by field
        
        Returns:
            Dictionary mapping field names to error messages
        """
        field_errors = {}
        for error in self.errors:
            field = error.get('field', 'general')
            message = error.get('message', 'Validation error')
            
            if field not in field_errors:
                field_errors[field] = []
            field_errors[field].append(message)
        
        return field_errors