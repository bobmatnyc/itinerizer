#!/usr/bin/env python3
"""
Standalone test for NLP parsing functionality
Tests the OpenRouter API key and parsing without Flask server
"""

import os
import sys
import json
from pathlib import Path

# Add the current directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

# Set up environment
basedir = Path(__file__).parent.parent
os.environ.update({
    'OPENROUTER_API_KEY': open(basedir / '.env.local').read().split('=')[1].strip(),
    'OPENROUTER_MODEL': 'openai/gpt-4o',
    'OPENROUTER_BASE_URL': 'https://openrouter.ai/api/v1',
    'OPENROUTER_TIMEOUT': '60',
    'OPENROUTER_MAX_TOKENS': '4000',
    'OPENROUTER_TEMPERATURE': '0.7'
})

def test_openrouter_client():
    """Test OpenRouter client initialization and API call"""
    print("=== Testing OpenRouter Client ===")
    
    try:
        from services.openrouter_client import OpenRouterClient
        print("✓ OpenRouterClient imported successfully")
        
        # Test client initialization
        client = OpenRouterClient()
        print(f"✓ Client initialized with model: {client.config.model}")
        print(f"✓ API key configured: {client.config.api_key[:20]}...")
        
        # Test parsing
        text = "Business trip to New York from San Francisco next Monday. Flying United at 8am, staying at Marriott Times Square for 3 nights. Client meeting Tuesday 2pm."
        print(f"\n--- Testing with sample text ---")
        print(f"Input: {text}")
        
        result = client.parse_itinerary_text(text)
        
        print(f"\n--- Parse Result ---")
        print(f"Success: {result.get('success')}")
        
        if result.get('success'):
            print(f"Model: {result.get('model_used')}")
            print(f"Tokens: {result.get('tokens_used')}")
            print(f"Data keys: {list(result.get('data', {}).keys())}")
            
            data = result.get('data', {})
            if 'title' in data:
                print(f"Title: {data['title']}")
            if 'segments' in data:
                print(f"Segments found: {len(data['segments'])}")
                for i, seg in enumerate(data['segments']):
                    print(f"  Segment {i+1}: {seg.get('type')} - {seg.get('title', seg.get('name', 'Unnamed'))}")
        else:
            print(f"Error: {result.get('error')}")
            print(f"Details: {result.get('details')}")
            
        return result
        
    except Exception as e:
        print(f"✗ Error testing OpenRouter client: {e}")
        import traceback
        traceback.print_exc()
        return None

def test_nlp_parser():
    """Test the full NLP parser"""
    print("\n=== Testing NLP Parser ===")
    
    try:
        from services.nlp_parser import ItineraryNLPParser
        print("✓ ItineraryNLPParser imported successfully")
        
        # Test parser initialization (without API client)
        parser = ItineraryNLPParser(api_client=None)
        print("✓ Parser initialized successfully")
        
        # Test parsing
        text = "Business trip to New York from San Francisco next Monday. Flying United at 8am, staying at Marriott Times Square for 3 nights. Client meeting Tuesday 2pm."
        print(f"\n--- Testing with sample text ---")
        print(f"Input: {text}")
        
        result = parser.parse(text)
        
        print(f"\n--- Parse Result ---")
        print(f"Success: {result.get('success')}")
        
        if result.get('success'):
            print(f"Model: {result.get('model_used')}")
            print(f"Tokens: {result.get('tokens_used')}")
            
            data = result.get('data', {})
            print(f"\n--- Parsed Data Structure ---")
            print(f"Title: {data.get('title')}")
            print(f"Start Date: {data.get('start_date')}")
            print(f"End Date: {data.get('end_date')}")
            print(f"Status: {data.get('status')}")
            print(f"Trip Type: {data.get('trip_type')}")
            
            if 'travelers' in data:
                print(f"Travelers: {len(data['travelers'])}")
                for i, traveler in enumerate(data['travelers']):
                    print(f"  Traveler {i+1}: {traveler.get('first_name')} {traveler.get('last_name')} ({traveler.get('type')})")
            
            if 'segments' in data:
                print(f"Segments: {len(data['segments'])}")
                for i, seg in enumerate(data['segments']):
                    print(f"  Segment {i+1}: {seg.get('type')} - {seg.get('title', seg.get('name', 'Unnamed'))}")
                    if seg.get('type') == 'FLIGHT':
                        print(f"    Flight: {seg.get('flight_number', 'N/A')} {seg.get('airline', {}).get('name', 'N/A')}")
                        print(f"    Route: {seg.get('origin', {}).get('name', 'N/A')} -> {seg.get('destination', {}).get('name', 'N/A')}")
                    elif seg.get('type') == 'HOTEL':
                        print(f"    Hotel: {seg.get('property', {}).get('name', 'N/A')}")
                        print(f"    Location: {seg.get('location', {}).get('name', 'N/A')}")
            
            extracted_info = result.get('extracted_info', {})
            if extracted_info:
                print(f"\n--- Extracted Information ---")
                for key, value in extracted_info.items():
                    if value:
                        print(f"  {key}: {value}")
        else:
            print(f"Error: {result.get('error')}")
            
        return result
        
    except Exception as e:
        print(f"✗ Error testing NLP parser: {e}")
        import traceback
        traceback.print_exc()
        return None

def test_environment_setup():
    """Test environment configuration"""
    print("=== Testing Environment Setup ===")
    
    # Check API key
    api_key = os.getenv('OPENROUTER_API_KEY')
    if api_key:
        print(f"✓ OPENROUTER_API_KEY configured: {api_key[:20]}...")
    else:
        print("✗ OPENROUTER_API_KEY not found")
        return False
    
    # Check other config
    model = os.getenv('OPENROUTER_MODEL', 'openai/gpt-4o')
    print(f"✓ Model: {model}")
    
    base_url = os.getenv('OPENROUTER_BASE_URL', 'https://openrouter.ai/api/v1')
    print(f"✓ Base URL: {base_url}")
    
    return True

def main():
    """Run all tests"""
    print("🔍 NLP Parsing Debug Test")
    print("=" * 50)
    
    # Test environment
    if not test_environment_setup():
        print("\n❌ Environment setup failed")
        return 1
    
    # Test OpenRouter client
    openrouter_result = test_openrouter_client()
    if not openrouter_result or not openrouter_result.get('success'):
        print("\n❌ OpenRouter client test failed")
        return 1
    
    # Test NLP parser
    parser_result = test_nlp_parser()
    if not parser_result or not parser_result.get('success'):
        print("\n❌ NLP parser test failed")
        return 1
    
    print("\n" + "=" * 50)
    print("🎉 All NLP parsing tests passed!")
    print("\n--- Summary ---")
    print(f"✓ OpenRouter API key working: {openrouter_result.get('model_used')}")
    print(f"✓ Tokens used: {openrouter_result.get('tokens_used')}")
    print(f"✓ Parsed segments: {len(parser_result.get('data', {}).get('segments', []))}")
    print(f"✓ Extract info: {len([k for k, v in parser_result.get('extracted_info', {}).items() if v])}")
    
    return 0

if __name__ == '__main__':
    sys.exit(main())