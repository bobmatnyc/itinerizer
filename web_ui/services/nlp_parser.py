"""
Natural Language Processing service for parsing itinerary text
"""

import logging
from typing import Dict, Any, Optional, List, Tuple
from datetime import datetime, date, timedelta
import re
import json

from .openrouter_client import OpenRouterClient
from api_client import ItinerizerAPIClient
from api_client.exceptions import APIError, APIValidationError

logger = logging.getLogger(__name__)


class ItineraryNLPParser:
    """Service for parsing natural language into structured itinerary data"""
    
    def __init__(self, openrouter_client: Optional[OpenRouterClient] = None,
                 api_client: Optional[ItinerizerAPIClient] = None):
        """
        Initialize NLP parser
        
        Args:
            openrouter_client: OpenRouter client instance
            api_client: Itinerizer API client for validation
        """
        self.openrouter = openrouter_client or OpenRouterClient()
        self.api_client = api_client
        
        # Compile regex patterns for common travel patterns
        self.patterns = self._compile_patterns()
        
        logger.info("NLP Parser initialized")
    
    def _compile_patterns(self) -> Dict[str, re.Pattern]:
        """Compile regex patterns for extracting travel information"""
        return {
            'date': re.compile(
                r'\b(?:january|february|march|april|may|june|july|august|september|october|november|december|'
                r'jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\s+\d{1,2}(?:st|nd|rd|th)?(?:\s*,?\s*\d{4})?\b|'
                r'\b\d{1,2}[-/]\d{1,2}(?:[-/]\d{2,4})?\b|'
                r'\b(?:next|this|last)\s+(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday|week|month)\b',
                re.IGNORECASE
            ),
            'time': re.compile(
                r'\b\d{1,2}(?::\d{2})?\s*(?:am|pm|AM|PM)\b|'
                r'\b(?:morning|afternoon|evening|night|noon|midnight)\b',
                re.IGNORECASE
            ),
            'flight': re.compile(
                r'\b(?:flight|flying|fly)\s+(?:on\s+)?([A-Z]{2})\s*(\d{1,4})\b|'
                r'\b([A-Z]{2})\s*(\d{1,4})\s+flight\b',
                re.IGNORECASE
            ),
            'airline': re.compile(
                r'\b(?:united|american|delta|southwest|jetblue|alaska|spirit|frontier|hawaiian|'
                r'lufthansa|british airways|air france|emirates|qatar|singapore)\b',
                re.IGNORECASE
            ),
            'airport': re.compile(
                r'\b[A-Z]{3}\b|'
                r'\b(?:JFK|LAX|ORD|DFW|ATL|SFO|EWR|LGA|BOS|SEA|DEN|PHX|LAS|MCO|MIA|IAH|MSP|DTW|PHL|CLT)\b',
                re.IGNORECASE
            ),
            'hotel': re.compile(
                r'\b(?:hotel|motel|inn|resort|lodge|staying at|accommodation)\s+(?:at\s+)?(?:the\s+)?([^,\.\n]+)',
                re.IGNORECASE
            ),
            'duration': re.compile(
                r'\b(\d+)\s*(day|night|week)s?\b',
                re.IGNORECASE
            ),
            'meeting': re.compile(
                r'\b(?:meeting|conference|appointment|presentation)\s+(?:at|with|on)\s+([^,\.\n]+)',
                re.IGNORECASE
            )
        }
    
    def parse(self, text: str, user_context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Parse natural language text into structured itinerary data
        
        Args:
            text: Natural language description of the itinerary
            user_context: Optional context like user preferences, home location, etc.
            
        Returns:
            Parsed and validated itinerary data
        """
        try:
            # Pre-process the text to extract structured information
            extracted_info = self._extract_structured_info(text)
            
            # Combine extracted info with user context
            combined_context = {
                'extracted': extracted_info,
                'user': user_context or {},
                'current_date': date.today().isoformat()
            }
            
            # Use OpenRouter to parse with enhanced context
            parse_result = self.openrouter.parse_itinerary_text(text, combined_context)
            
            if not parse_result['success']:
                return parse_result
            
            # Post-process the parsed data
            processed_data = self._post_process(parse_result['data'], extracted_info)
            
            # Validate if API client is available
            if self.api_client:
                validation_result = self._validate_with_api(processed_data)
                if not validation_result['success']:
                    return validation_result
            
            return {
                'success': True,
                'data': processed_data,
                'extracted_info': extracted_info,
                'model_used': parse_result.get('model_used'),
                'tokens_used': parse_result.get('tokens_used')
            }
            
        except Exception as e:
            logger.error(f"Error parsing itinerary text: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def _extract_structured_info(self, text: str) -> Dict[str, Any]:
        """Extract structured information using regex patterns"""
        info = {
            'dates': [],
            'times': [],
            'flights': [],
            'airlines': [],
            'airports': [],
            'hotels': [],
            'durations': [],
            'meetings': []
        }
        
        # Extract dates
        for match in self.patterns['date'].finditer(text):
            info['dates'].append(match.group())
        
        # Extract times
        for match in self.patterns['time'].finditer(text):
            info['times'].append(match.group())
        
        # Extract flight numbers
        for match in self.patterns['flight'].finditer(text):
            groups = match.groups()
            # Handle both patterns: pattern 1 uses groups 1,2 and pattern 2 uses groups 3,4
            airline_code = groups[0] or (groups[2] if len(groups) > 2 else None)
            flight_num = groups[1] or (groups[3] if len(groups) > 3 else None)
            if airline_code and flight_num:
                info['flights'].append(f"{airline_code}{flight_num}")
        
        # Extract airlines
        for match in self.patterns['airline'].finditer(text):
            info['airlines'].append(match.group())
        
        # Extract airports
        for match in self.patterns['airport'].finditer(text):
            info['airports'].append(match.group().upper())
        
        # Extract hotels
        for match in self.patterns['hotel'].finditer(text):
            hotel_name = match.group(1).strip()
            if hotel_name:
                info['hotels'].append(hotel_name)
        
        # Extract durations
        for match in self.patterns['duration'].finditer(text):
            info['durations'].append({
                'value': int(match.group(1)),
                'unit': match.group(2).lower()
            })
        
        # Extract meetings
        for match in self.patterns['meeting'].finditer(text):
            meeting_info = match.group(1).strip()
            if meeting_info:
                info['meetings'].append(meeting_info)
        
        return info
    
    def _post_process(self, data: Dict[str, Any], extracted_info: Dict[str, Any]) -> Dict[str, Any]:
        """Post-process the parsed data with extracted information"""
        
        # Enhance flight segments with extracted flight numbers
        if 'segments' in data and extracted_info['flights']:
            flight_index = 0
            for segment in data['segments']:
                if segment.get('type') == 'FLIGHT' and flight_index < len(extracted_info['flights']):
                    if not segment.get('flight_number'):
                        segment['flight_number'] = extracted_info['flights'][flight_index]
                        flight_index += 1
        
        # Enhance with extracted airlines
        if 'segments' in data and extracted_info['airlines']:
            for segment in data['segments']:
                if segment.get('type') == 'FLIGHT' and not segment.get('airline', {}).get('name'):
                    for airline in extracted_info['airlines']:
                        if airline.lower() in str(segment).lower():
                            segment['airline'] = {'name': airline.title()}
                            break
        
        # Enhance with extracted airports
        if 'segments' in data and extracted_info['airports']:
            for segment in data['segments']:
                if segment.get('type') == 'FLIGHT':
                    # Try to match airports to origin/destination
                    if len(extracted_info['airports']) >= 2:
                        if not segment.get('origin', {}).get('code'):
                            segment.setdefault('origin', {})['code'] = extracted_info['airports'][0]
                        if not segment.get('destination', {}).get('code'):
                            segment.setdefault('destination', {})['code'] = extracted_info['airports'][1]
        
        return data
    
    def _validate_with_api(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate the parsed data with the API"""
        try:
            validation_result = self.api_client.validate_itinerary(data)
            
            if validation_result.get('valid', True):
                return {
                    'success': True,
                    'data': data
                }
            else:
                return {
                    'success': False,
                    'error': 'Validation failed',
                    'validation_errors': validation_result.get('errors', [])
                }
        
        except APIValidationError as e:
            return {
                'success': False,
                'error': 'Validation failed',
                'validation_errors': e.errors
            }
        except Exception as e:
            # Log validation error but don't fail the parse
            logger.warning(f"Validation failed: {e}")
            return {
                'success': True,
                'data': data,
                'warning': 'Could not validate with API'
            }
    
    def enhance_itinerary(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Enhance an existing itinerary with AI suggestions
        
        Args:
            data: Current itinerary data
            
        Returns:
            Enhanced itinerary with suggestions
        """
        try:
            suggestions = self.openrouter.suggest_improvements(data)
            
            if suggestions['success']:
                return {
                    'success': True,
                    'original': data,
                    'suggestions': suggestions['suggestions']
                }
            else:
                return suggestions
                
        except Exception as e:
            logger.error(f"Error enhancing itinerary: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def parse_partial(self, text: str, existing_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Parse partial text to add to an existing itinerary
        
        Args:
            text: Natural language description of additional segments
            existing_data: Current itinerary data
            
        Returns:
            Updated itinerary data
        """
        try:
            context = {
                'existing_itinerary': existing_data,
                'instruction': 'Add these new segments to the existing itinerary'
            }
            
            parse_result = self.openrouter.parse_itinerary_text(text, context)
            
            if not parse_result['success']:
                return parse_result
            
            # Merge new segments with existing data
            new_data = parse_result['data']
            
            if 'segments' in new_data:
                existing_data.setdefault('segments', []).extend(new_data['segments'])
            
            return {
                'success': True,
                'data': existing_data
            }
            
        except Exception as e:
            logger.error(f"Error parsing partial text: {e}")
            return {
                'success': False,
                'error': str(e)
            }