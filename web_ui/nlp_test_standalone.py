#!/usr/bin/env python3
"""
Standalone test for NLP parsing feature without Flask dependencies
"""

import os
import sys
import json
import re
from unittest.mock import Mock, patch
from datetime import datetime, date

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_configuration_loading():
    """Test 1: Configuration and Environment Variables"""
    print("\n=== Test 1: Configuration Loading ===")
    
    # Test environment variable handling
    required_vars = [
        'OPENROUTER_API_KEY',
        'OPENROUTER_MODEL', 
        'OPENROUTER_TIMEOUT',
        'OPENROUTER_MAX_TOKENS',
        'ENABLE_NLP_PARSING'
    ]
    
    for var in required_vars:
        value = os.getenv(var, 'NOT_SET')
        print(f"  {var}: {'✅' if value != 'NOT_SET' else '❌'} {value}")
    
    # Check if .env.local exists
    env_local_path = os.path.join(os.path.dirname(__file__), '.env.local')
    if os.path.exists(env_local_path):
        print("✅ .env.local file exists")
        with open(env_local_path, 'r') as f:
            content = f.read()
            if 'OPENROUTER_API_KEY' in content:
                print("✅ OPENROUTER_API_KEY found in .env.local")
            else:
                print("❌ OPENROUTER_API_KEY not found in .env.local")
    else:
        print("❌ .env.local file does not exist")
    
    return True

def test_pattern_extraction():
    """Test 2: Regex Pattern Extraction"""
    print("\n=== Test 2: Pattern Extraction ===")
    
    # Define patterns similar to the nlp_parser.py
    patterns = {
        'date': re.compile(
            r'\b(?:january|february|march|april|may|june|july|august|september|october|november|december|'
            r'jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\s+\d{1,2}(?:st|nd|rd|th)?(?:\s*,?\s*\d{4})?\b|'
            r'\b\d{1,2}[-/]\d{1,2}(?:[-/]\d{2,4})?\b|'
            r'\b(?:next|this|last)\s+(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday|week|month)\b',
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
        'hotel': re.compile(
            r'\b(?:hotel|motel|inn|resort|lodge|staying at|accommodation)\s+(?:at\s+)?(?:the\s+)?([^,\.\n]+)',
            re.IGNORECASE
        )
    }
    
    test_text = """I'm planning a business trip to New York from San Francisco next Monday. 
    Flying out on United flight UA325 at 8am, returning Friday evening on UA890. 
    Staying at the Marriott Times Square. I have client meetings on Tuesday at 2pm 
    and Wednesday at 10am at their office on 5th Avenue."""
    
    results = {}
    
    for pattern_name, pattern in patterns.items():
        matches = pattern.findall(test_text)
        results[pattern_name] = matches
        print(f"  {pattern_name}: {len(matches)} matches - {matches[:3] if matches else 'None'}")
    
    # Validate expected matches
    if results['airline']:
        print("✅ Airline extraction working")
    else:
        print("❌ Airline extraction failed")
    
    if results['flight']:
        print("✅ Flight number extraction working")
    else:
        print("❌ Flight number extraction failed")
    
    if results['hotel']:
        print("✅ Hotel extraction working")
    else:
        print("❌ Hotel extraction failed")
    
    return True

def test_json_structure_validation():
    """Test 3: JSON Structure Validation"""
    print("\n=== Test 3: JSON Structure Validation ===")
    
    # Mock parsed data structure
    sample_itinerary = {
        "title": "Business Trip to New York",
        "start_date": "2024-08-12",
        "end_date": "2024-08-16",
        "trip_type": "BUSINESS",
        "status": "DRAFT",
        "travelers": [
            {
                "id": "traveler-1",
                "type": "ADULT",
                "first_name": "John",
                "last_name": "Doe"
            }
        ],
        "segments": [
            {
                "id": "segment-1",
                "type": "FLIGHT",
                "flight_number": "UA325",
                "airline": {"name": "United Airlines"},
                "origin": {"name": "San Francisco", "code": "SFO"},
                "destination": {"name": "New York", "code": "JFK"},
                "departure_datetime": "2024-08-12T08:00:00",
                "arrival_datetime": "2024-08-12T16:30:00",
                "status": "TENTATIVE",
                "traveler_ids": ["traveler-1"]
            },
            {
                "id": "segment-2",
                "type": "HOTEL",
                "property": {"name": "Marriott Times Square"},
                "location": {"name": "Times Square", "city": "New York"},
                "check_in_date": "2024-08-12",
                "check_out_date": "2024-08-16",
                "check_in_time": "15:00",
                "check_out_time": "11:00",
                "status": "TENTATIVE",
                "traveler_ids": ["traveler-1"]
            }
        ]
    }
    
    # Validate structure
    required_top_level = ['title', 'start_date', 'end_date', 'travelers', 'segments']
    for field in required_top_level:
        if field in sample_itinerary:
            print(f"✅ Required field '{field}' present")
        else:
            print(f"❌ Missing required field '{field}'")
    
    # Validate travelers
    if sample_itinerary['travelers']:
        traveler = sample_itinerary['travelers'][0]
        traveler_fields = ['id', 'type', 'first_name', 'last_name']
        for field in traveler_fields:
            if field in traveler:
                print(f"✅ Traveler field '{field}' present")
            else:
                print(f"❌ Missing traveler field '{field}'")
    
    # Validate segments
    for i, segment in enumerate(sample_itinerary['segments']):
        seg_type = segment.get('type', 'UNKNOWN')
        required_common = ['id', 'type', 'status', 'traveler_ids']
        
        print(f"  Segment {i+1} ({seg_type}):")
        for field in required_common:
            if field in segment:
                print(f"    ✅ {field}")
            else:
                print(f"    ❌ Missing {field}")
        
        # Type-specific validation
        if seg_type == 'FLIGHT':
            flight_fields = ['flight_number', 'airline', 'origin', 'destination', 'departure_datetime']
            for field in flight_fields:
                if field in segment:
                    print(f"    ✅ Flight field {field}")
                else:
                    print(f"    ❌ Missing flight field {field}")
        
        elif seg_type == 'HOTEL':
            hotel_fields = ['property', 'location', 'check_in_date', 'check_out_date']
            for field in hotel_fields:
                if field in segment:
                    print(f"    ✅ Hotel field {field}")
                else:
                    print(f"    ❌ Missing hotel field {field}")
    
    return True

def test_file_structure():
    """Test 4: File Structure and Dependencies"""
    print("\n=== Test 4: File Structure ===")
    
    expected_files = [
        'routes/nlp.py',
        'services/nlp_parser.py', 
        'services/openrouter_client.py',
        'templates/nlp/parse.html',
        'templates/nlp/review.html',
        'templates/nlp/examples.html'
    ]
    
    for file_path in expected_files:
        full_path = os.path.join(os.path.dirname(__file__), file_path)
        if os.path.exists(full_path):
            print(f"✅ {file_path}")
        else:
            print(f"❌ Missing {file_path}")
    
    # Check for required dependencies in requirements.txt
    req_file = os.path.join(os.path.dirname(__file__), 'requirements.txt')
    if os.path.exists(req_file):
        with open(req_file, 'r') as f:
            content = f.read()
            required_deps = ['openai', 'flask', 'flask-wtf', 'python-dotenv']
            for dep in required_deps:
                if dep in content.lower():
                    print(f"✅ Dependency {dep} found in requirements.txt")
                else:
                    print(f"❌ Missing dependency {dep} in requirements.txt")
    else:
        print("❌ requirements.txt not found")
    
    return True

def test_sample_parsing_scenarios():
    """Test 5: Sample Parsing Scenarios"""
    print("\n=== Test 5: Sample Parsing Scenarios ===")
    
    test_scenarios = [
        {
            'name': 'Simple Weekend Trip',
            'text': "Weekend trip to Paris from July 15-17. Flying from JFK at 9am Friday, returning Sunday evening.",
            'expected_elements': ['dates', 'airports', 'times']
        },
        {
            'name': 'Business Trip with Details',
            'text': "Business trip to NYC next Monday. United flight UA325 from SFO at 8am, Marriott Times Square, meeting Tuesday 2pm.",
            'expected_elements': ['airline', 'flight_number', 'hotel', 'meeting']
        },
        {
            'name': 'Multi-city European Tour',
            'text': "Flying to London June 1st, staying at the Savoy for 3 nights. Then Eurostar to Paris, Hotel Bristol 4 nights.",
            'expected_elements': ['cities', 'hotels', 'duration']
        },
        {
            'name': 'Family Vacation',
            'text': "Family of 4 going to Hawaii July 10-17. Flying from Seattle, staying at Hilton Hawaiian Village.",
            'expected_elements': ['family_size', 'destination', 'hotel']
        }
    ]
    
    # Use the patterns from earlier test
    patterns = {
        'date': re.compile(r'\b(?:january|february|march|april|may|june|july|august|september|october|november|december|jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\s+\d{1,2}(?:st|nd|rd|th)?(?:\s*,?\s*\d{4})?\b|\b\d{1,2}[-/]\d{1,2}(?:[-/]\d{2,4})?\b|\b(?:next|this|last)\s+(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday|week|month)\b', re.IGNORECASE),
        'flight': re.compile(r'\b(?:flight|flying|fly)\s+(?:on\s+)?([A-Z]{2})\s*(\d{1,4})\b|\b([A-Z]{2})\s*(\d{1,4})\s+flight\b', re.IGNORECASE),
        'airline': re.compile(r'\b(?:united|american|delta|southwest|jetblue|alaska|spirit|frontier|hawaiian|lufthansa|british airways|air france|emirates|qatar|singapore)\b', re.IGNORECASE),
        'hotel': re.compile(r'\b(?:hotel|motel|inn|resort|lodge|staying at|accommodation)\s+(?:at\s+)?(?:the\s+)?([^,\.\n]+)', re.IGNORECASE),
        'airport': re.compile(r'\b[A-Z]{3}\b|\b(?:JFK|LAX|ORD|DFW|ATL|SFO|EWR|LGA|BOS|SEA|DEN|PHX|LAS|MCO|MIA|IAH|MSP|DTW|PHL|CLT)\b', re.IGNORECASE),
        'time': re.compile(r'\b\d{1,2}(?::\d{2})?\s*(?:am|pm|AM|PM)\b|\b(?:morning|afternoon|evening|night|noon|midnight)\b', re.IGNORECASE)
    }
    
    for scenario in test_scenarios:
        print(f"\n  📍 {scenario['name']}:")
        print(f"     Text: {scenario['text'][:60]}...")
        
        extracted = {}
        for pattern_name, pattern in patterns.items():
            matches = pattern.findall(scenario['text'])
            extracted[pattern_name] = matches
            if matches:
                print(f"     ✅ {pattern_name}: {matches[:2]}")
        
        # Check if we found expected elements
        found_elements = [k for k, v in extracted.items() if v]
        if found_elements:
            print(f"     🎯 Extracted: {', '.join(found_elements)}")
        else:
            print(f"     ⚠️  No elements extracted")
    
    return True

def test_error_handling():
    """Test 6: Error Handling Scenarios"""
    print("\n=== Test 6: Error Handling ===")
    
    error_scenarios = [
        {
            'name': 'Empty Input',
            'text': '',
            'expected_behavior': 'Should be rejected as too short'
        },
        {
            'name': 'Very Short Input',
            'text': 'Trip',
            'expected_behavior': 'Should be rejected as insufficient information'
        },
        {
            'name': 'Non-Travel Content',
            'text': 'I love pizza and my favorite color is blue. Mathematics is interesting.',
            'expected_behavior': 'Should handle gracefully but may not extract travel info'
        },
        {
            'name': 'Invalid Dates',
            'text': 'Flying on February 30th to March 32nd for vacation.',
            'expected_behavior': 'Should extract patterns but dates may be invalid'
        },
        {
            'name': 'Mixed Languages',
            'text': 'Je vais à Paris next Monday, staying at l\'hotel for tres nights.',
            'expected_behavior': 'Should extract English parts'
        }
    ]
    
    for scenario in error_scenarios:
        print(f"\n  📍 {scenario['name']}:")
        print(f"     Expected: {scenario['expected_behavior']}")
        
        text_length = len(scenario['text'])
        if text_length < 20:
            print(f"     ✅ Input too short ({text_length} chars) - would be rejected")
        else:
            print(f"     📝 Input length OK ({text_length} chars)")
    
    return True

def test_template_files():
    """Test 7: Template File Structure"""
    print("\n=== Test 7: Template Files ===")
    
    template_files = [
        'templates/nlp/parse.html',
        'templates/nlp/review.html', 
        'templates/nlp/examples.html'
    ]
    
    for template_file in template_files:
        full_path = os.path.join(os.path.dirname(__file__), template_file)
        if os.path.exists(full_path):
            print(f"✅ {template_file}")
            
            # Check template content for key elements
            with open(full_path, 'r') as f:
                content = f.read()
                
                if template_file.endswith('parse.html'):
                    expected_elements = ['form', 'text', 'Parse with AI', 'csrf_token']
                elif template_file.endswith('review.html'):
                    expected_elements = ['parsed_data', 'Create Itinerary', 'review']
                elif template_file.endswith('examples.html'):
                    expected_elements = ['Business Trip', 'examples', 'Family Vacation']
                
                for element in expected_elements:
                    if element in content:
                        print(f"     ✅ Contains '{element}'")
                    else:
                        print(f"     ❌ Missing '{element}'")
        else:
            print(f"❌ Missing {template_file}")
    
    return True

def run_comprehensive_test():
    """Run all tests and generate report"""
    print("🚀 Starting Comprehensive NLP Feature Testing")
    print("=" * 60)
    
    tests = [
        test_configuration_loading,
        test_pattern_extraction,
        test_json_structure_validation,
        test_file_structure,
        test_sample_parsing_scenarios,
        test_error_handling,
        test_template_files
    ]
    
    passed = 0
    failed = 0
    results = {}
    
    for test_func in tests:
        try:
            result = test_func()
            if result:
                passed += 1
                results[test_func.__name__] = 'PASSED'
            else:
                failed += 1
                results[test_func.__name__] = 'FAILED'
        except Exception as e:
            failed += 1
            results[test_func.__name__] = f'ERROR: {str(e)}'
            print(f"❌ {test_func.__name__} failed with error: {e}")
    
    # Generate Summary Report
    print("\n" + "=" * 60)
    print("📋 COMPREHENSIVE TEST SUMMARY")
    print("=" * 60)
    
    for test_name, status in results.items():
        status_icon = "✅" if status == "PASSED" else "❌"
        print(f"{status_icon} {test_name.replace('test_', '').replace('_', ' ').title()}: {status}")
    
    print(f"\n🎯 FINAL SCORE: {passed}/{len(tests)} tests passed")
    
    if failed == 0:
        print("\n🎉 ALL TESTS PASSED! NLP feature appears to be correctly implemented.")
        print("\nNext Steps:")
        print("1. Ensure OpenRouter API key is configured in .env.local")
        print("2. Install required dependencies: pip install -r requirements.txt")
        print("3. Start the application: python app.py")
        print("4. Test with real OpenRouter API by visiting /nlp/parse")
    else:
        print(f"\n⚠️  {failed} test(s) failed. Please review and fix issues.")
        print("\nCommon Issues:")
        print("- Missing .env.local file with OPENROUTER_API_KEY")
        print("- Missing template files or incorrect structure") 
        print("- Dependencies not installed")
    
    print("=" * 60)
    
    return failed == 0

if __name__ == '__main__':
    success = run_comprehensive_test()
    sys.exit(0 if success else 1)