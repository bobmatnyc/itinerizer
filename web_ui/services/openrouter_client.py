"""
OpenRouter API client for interacting with LLM models
"""

import os
import logging
from typing import Dict, Any, Optional, List
from dataclasses import dataclass
import json

from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables - look in parent directory
from pathlib import Path
basedir = Path(__file__).parent.parent.parent
load_dotenv(basedir / '.env.local')

logger = logging.getLogger(__name__)


@dataclass
class OpenRouterConfig:
    """Configuration for OpenRouter API"""
    api_key: str
    base_url: str = "https://openrouter.ai/api/v1"
    model: str = "openai/gpt-4o"
    timeout: int = 60
    max_tokens: int = 4000
    temperature: float = 0.7
    rate_limit: int = 10  # requests per minute
    
    @classmethod
    def from_env(cls) -> 'OpenRouterConfig':
        """Create config from environment variables"""
        return cls(
            api_key=os.getenv('OPENROUTER_API_KEY', ''),
            base_url=os.getenv('OPENROUTER_BASE_URL', 'https://openrouter.ai/api/v1'),
            model=os.getenv('OPENROUTER_MODEL', 'openai/gpt-4o'),
            timeout=int(os.getenv('OPENROUTER_TIMEOUT', '60')),
            max_tokens=int(os.getenv('OPENROUTER_MAX_TOKENS', '4000')),
            temperature=float(os.getenv('OPENROUTER_TEMPERATURE', '0.7')),
            rate_limit=int(os.getenv('OPENROUTER_RATE_LIMIT', '10'))
        )


class OpenRouterClient:
    """Client for interacting with OpenRouter API"""
    
    def __init__(self, config: Optional[OpenRouterConfig] = None):
        """
        Initialize OpenRouter client
        
        Args:
            config: OpenRouter configuration (uses env vars if not provided)
        """
        self.config = config or OpenRouterConfig.from_env()
        
        if not self.config.api_key:
            raise ValueError("OpenRouter API key is required. Set OPENROUTER_API_KEY in .env.local")
        
        # Initialize OpenAI client with OpenRouter settings
        self.client = OpenAI(
            api_key=self.config.api_key,
            base_url=self.config.base_url,
            timeout=self.config.timeout,
            default_headers={
                "HTTP-Referer": "http://localhost:5000",  # Required by OpenRouter
                "X-Title": "Itinerizer Web UI"  # Optional, for OpenRouter dashboard
            }
        )
        
        logger.info(f"OpenRouter client initialized with model: {self.config.model}")
    
    def parse_itinerary_text(self, text: str, additional_context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Parse natural language text into structured itinerary data
        
        Args:
            text: Natural language description of itinerary
            additional_context: Optional context like user preferences, defaults, etc.
            
        Returns:
            Parsed itinerary data in JSON format
        """
        try:
            # Build the system prompt with schema information
            system_prompt = self._build_system_prompt()
            
            # Build the user prompt with context
            user_prompt = self._build_user_prompt(text, additional_context)
            
            # Make API call to OpenRouter
            response = self.client.chat.completions.create(
                model=self.config.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=self.config.temperature,
                max_tokens=self.config.max_tokens,
                response_format={"type": "json_object"}  # Ensure JSON response
            )
            
            # Extract and parse the response
            content = response.choices[0].message.content
            parsed_data = json.loads(content)
            
            # Validate and enhance the parsed data
            validated_data = self._validate_and_enhance(parsed_data)
            
            logger.info("Successfully parsed itinerary text")
            return {
                "success": True,
                "data": validated_data,
                "model_used": self.config.model,
                "tokens_used": response.usage.total_tokens if response.usage else None
            }
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON response: {e}")
            return {
                "success": False,
                "error": "Failed to parse AI response as JSON",
                "details": str(e)
            }
        except Exception as e:
            logger.error(f"Error parsing itinerary text: {e}")
            return {
                "success": False,
                "error": "Failed to parse itinerary text",
                "details": str(e)
            }
    
    def _build_system_prompt(self) -> str:
        """Build the system prompt with schema information"""
        return """You are an expert travel itinerary parser. Your task is to convert natural language descriptions of travel plans into structured JSON data following the Itinerizer schema.

IMPORTANT SCHEMA REQUIREMENTS:

1. REQUIRED FIELDS:
   - title: string (max 255 chars)
   - start_date: string (YYYY-MM-DD format)
   - end_date: string (YYYY-MM-DD format)
   - travelers: array of traveler objects (at least one required)

2. TRAVELER OBJECT:
   {
     "type": "ADULT" | "CHILD" | "INFANT" | "SENIOR",
     "first_name": string (required),
     "last_name": string (required),
     "email": string (optional),
     "phone": string (optional)
   }

3. SEGMENT TYPES (for segments array):
   - FLIGHT: Requires flight_number, airline, origin, destination, departure_datetime, arrival_datetime
   - HOTEL: Requires property, location, check_in_date, check_out_date
   - MEETING: Requires title, location, start_datetime, end_datetime
   - ACTIVITY: Requires name, location, start_datetime, end_datetime
   - TRANSFER: Requires pickup_location, dropoff_location, start_datetime, end_datetime
   - CUSTOM: Requires title, start_datetime, end_datetime

4. STATUS VALUES:
   - Itinerary: DRAFT, PLANNED, CONFIRMED, IN_PROGRESS, COMPLETED, CANCELLED
   - Segments: TENTATIVE, CONFIRMED, WAITLISTED, CANCELLED, COMPLETED

5. LOCATION OBJECT:
   {
     "name": string (required),
     "code": string (optional, like airport codes),
     "city": string (optional),
     "country": string (optional, 2-letter code)
   }

6. DATETIME FORMAT:
   Use ISO 8601 format: "YYYY-MM-DDTHH:MM:SS"

PARSING RULES:
1. Extract all mentioned dates and times
2. Infer reasonable defaults when information is missing
3. Use TENTATIVE status for unconfirmed segments
4. Default to ADULT for traveler type unless specified
5. Create proper segment objects based on context
6. Always include traveler_ids array in segments (use placeholder UUIDs)
7. Generate a descriptive title if not explicitly provided
8. Set trip_type based on content: BUSINESS, LEISURE, or MIXED

OUTPUT FORMAT:
Return a valid JSON object that can be directly used to create an itinerary."""
    
    def _build_user_prompt(self, text: str, context: Optional[Dict[str, Any]] = None) -> str:
        """Build the user prompt with the text and context"""
        prompt = f"""Parse the following travel itinerary description into structured JSON:

DESCRIPTION:
{text}

"""
        
        if context:
            prompt += f"""ADDITIONAL CONTEXT:
{json.dumps(context, indent=2)}

"""
        
        prompt += """Please generate a complete itinerary JSON object with:
1. All mentioned flights, hotels, meetings, and activities as segments
2. Inferred dates and times where reasonable
3. At least one traveler (create default if not mentioned)
4. Proper status values
5. Valid location objects

Return ONLY the JSON object, no additional text."""
        
        return prompt
    
    def _validate_and_enhance(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate and enhance the parsed data"""
        from datetime import datetime, date
        import uuid
        
        # Ensure required fields exist
        if 'title' not in data or not data['title']:
            data['title'] = 'Travel Itinerary'
        
        # Ensure dates are present and valid
        if 'start_date' not in data:
            # Try to infer from segments
            if 'segments' in data and data['segments']:
                earliest = min(seg.get('start_datetime', seg.get('departure_datetime', '')) 
                              for seg in data['segments'] if seg.get('start_datetime') or seg.get('departure_datetime'))
                if earliest:
                    data['start_date'] = earliest.split('T')[0]
                else:
                    data['start_date'] = date.today().isoformat()
            else:
                data['start_date'] = date.today().isoformat()
        
        if 'end_date' not in data:
            # Try to infer from segments
            if 'segments' in data and data['segments']:
                latest = max(seg.get('end_datetime', seg.get('arrival_datetime', '')) 
                            for seg in data['segments'] if seg.get('end_datetime') or seg.get('arrival_datetime'))
                if latest:
                    data['end_date'] = latest.split('T')[0]
                else:
                    data['end_date'] = data['start_date']
            else:
                data['end_date'] = data['start_date']
        
        # Ensure at least one traveler
        if 'travelers' not in data or not data['travelers']:
            data['travelers'] = [{
                'id': str(uuid.uuid4()),
                'type': 'ADULT',
                'first_name': 'Primary',
                'last_name': 'Traveler'
            }]
        else:
            # Add IDs to travelers if missing
            for traveler in data['travelers']:
                if 'id' not in traveler:
                    traveler['id'] = str(uuid.uuid4())
                if 'type' not in traveler:
                    traveler['type'] = 'ADULT'
        
        # Process segments
        if 'segments' in data:
            traveler_ids = [t['id'] for t in data['travelers']]
            
            for segment in data['segments']:
                # Add segment ID if missing
                if 'id' not in segment:
                    segment['id'] = str(uuid.uuid4())
                
                # Add traveler_ids if missing
                if 'traveler_ids' not in segment or not segment['traveler_ids']:
                    segment['traveler_ids'] = traveler_ids
                
                # Ensure status
                if 'status' not in segment:
                    segment['status'] = 'TENTATIVE'
                
                # Process segment-specific fields
                if segment.get('type') == 'FLIGHT':
                    # Ensure required flight fields
                    if 'airline' not in segment:
                        segment['airline'] = {'name': 'Unknown Airline'}
                    elif isinstance(segment['airline'], str):
                        segment['airline'] = {'name': segment['airline']}
                    
                    # Process origin/destination
                    for field in ['origin', 'destination']:
                        if field in segment and isinstance(segment[field], str):
                            segment[field] = {'name': segment[field]}
                
                elif segment.get('type') == 'HOTEL':
                    # Ensure required hotel fields
                    if 'property' not in segment:
                        segment['property'] = {'name': 'Hotel'}
                    elif isinstance(segment['property'], str):
                        segment['property'] = {'name': segment['property']}
                    
                    if 'location' not in segment:
                        segment['location'] = {'name': 'Hotel Location'}
                    elif isinstance(segment['location'], str):
                        segment['location'] = {'name': segment['location']}
                    
                    # Default check-in/out times
                    if 'check_in_time' not in segment:
                        segment['check_in_time'] = '15:00'
                    if 'check_out_time' not in segment:
                        segment['check_out_time'] = '11:00'
        
        # Set default status if missing
        if 'status' not in data:
            data['status'] = 'DRAFT'
        
        # Set trip type if missing
        if 'trip_type' not in data:
            # Try to infer from content
            has_meeting = any(seg.get('type') == 'MEETING' for seg in data.get('segments', []))
            data['trip_type'] = 'BUSINESS' if has_meeting else 'LEISURE'
        
        return data
    
    def suggest_improvements(self, itinerary_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Suggest improvements or additions to an itinerary
        
        Args:
            itinerary_data: Current itinerary data
            
        Returns:
            Suggestions and improvements
        """
        try:
            prompt = f"""Review this travel itinerary and suggest improvements:

{json.dumps(itinerary_data, indent=2)}

Provide suggestions for:
1. Missing information that should be added
2. Potential scheduling conflicts
3. Recommended activities or services
4. Travel tips for the destinations

Return as JSON with structure:
{{
  "missing_info": [],
  "conflicts": [],
  "recommendations": [],
  "tips": []
}}"""
            
            response = self.client.chat.completions.create(
                model=self.config.model,
                messages=[
                    {"role": "system", "content": "You are a travel planning expert."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=2000,
                response_format={"type": "json_object"}
            )
            
            suggestions = json.loads(response.choices[0].message.content)
            
            return {
                "success": True,
                "suggestions": suggestions
            }
            
        except Exception as e:
            logger.error(f"Error getting suggestions: {e}")
            return {
                "success": False,
                "error": str(e)
            }