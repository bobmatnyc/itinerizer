#!/usr/bin/env python3
"""
Integration test for NLP parsing feature with mocked dependencies
"""

import os
import sys
import json
import tempfile
from unittest.mock import Mock, patch, MagicMock
import logging

# Suppress logging noise
logging.getLogger().setLevel(logging.WARNING)

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_web_app_startup():
    """Test that the web application can start with NLP feature enabled"""
    print("\n=== Testing Web Application Startup ===")
    
    # Mock environment with test API key
    test_env = {
        'OPENROUTER_API_KEY': 'test-key-12345',
        'ENABLE_NLP_PARSING': 'true',
        'FLASK_ENV': 'testing'
    }
    
    with patch.dict(os.environ, test_env):
        try:
            # Import and create app
            from app import create_app
            app = create_app('testing')
            
            # Test app creation
            assert app is not None, "App should be created"
            print("✅ Flask app created successfully")
            
            # Test NLP blueprint registration
            blueprint_names = [bp.name for bp in app.blueprints.values()]
            assert 'nlp' in blueprint_names, "NLP blueprint should be registered"
            print("✅ NLP blueprint registered")
            
            # Test configuration
            assert app.config.get('ENABLE_NLP_PARSING'), "NLP parsing should be enabled"
            print("✅ NLP parsing feature enabled in config")
            
            # Test routes exist
            with app.test_client() as client:
                # Test redirect when API key is mocked but not actually valid
                response = client.get('/nlp/parse')
                # Should either load the page (200) or redirect due to invalid key (302)
                assert response.status_code in [200, 302], f"Parse route should be accessible, got {response.status_code}"
                print(f"✅ Parse route accessible (status: {response.status_code})")
                
                # Test examples page
                response = client.get('/nlp/examples')
                assert response.status_code == 200, "Examples page should load"
                print("✅ Examples page loads successfully")
                
                # Test that examples contain expected data
                content = response.get_data(as_text=True)
                assert 'Business Trip' in content or 'examples' in content, "Examples should contain business trip data"
                print("✅ Examples page contains expected content")
            
            return True
            
        except Exception as e:
            print(f"❌ App startup failed: {e}")
            return False

def test_nlp_service_initialization():
    """Test NLP service components"""
    print("\n=== Testing NLP Service Components ===")
    
    try:
        # Test OpenRouter client
        with patch('services.openrouter_client.OpenAI') as mock_openai:
            mock_client = Mock()
            mock_openai.return_value = mock_client
            
            from services.openrouter_client import OpenRouterClient, OpenRouterConfig
            
            config = OpenRouterConfig(api_key="test-key")
            client = OpenRouterClient(config)
            
            assert client.config.api_key == "test-key", "Config should be set correctly"
            print("✅ OpenRouter client initializes with config")
            
            # Test client creation
            mock_openai.assert_called_once()
            print("✅ OpenAI client created with proper parameters")
        
        # Test NLP Parser
        from services.nlp_parser import ItineraryNLPParser
        from api_client import ItinerizerAPIClient
        
        mock_api_client = Mock(spec=ItinerizerAPIClient)
        mock_openrouter_client = Mock()
        
        parser = ItineraryNLPParser(mock_openrouter_client, mock_api_client)
        
        assert parser.openrouter == mock_openrouter_client, "OpenRouter client should be set"
        assert parser.api_client == mock_api_client, "API client should be set"
        assert hasattr(parser, 'patterns'), "Regex patterns should be compiled"
        print("✅ NLP Parser initializes correctly")
        
        return True
        
    except Exception as e:
        print(f"❌ Service initialization failed: {e}")
        return False

def test_parsing_with_mocked_api():
    """Test parsing functionality with mocked OpenRouter API"""
    print("\n=== Testing Parsing with Mocked API ===")
    
    try:
        with patch('services.openrouter_client.OpenAI') as mock_openai:
            # Create mock response
            mock_response = Mock()
            mock_response.choices[0].message.content = json.dumps({
                "title": "Business Trip to New York",
                "start_date": "2024-08-12",
                "end_date": "2024-08-16",
                "trip_type": "BUSINESS",
                "status": "DRAFT",
                "travelers": [{
                    "id": "traveler-1",
                    "type": "ADULT",
                    "first_name": "John",
                    "last_name": "Doe"
                }],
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
                    }
                ]
            })
            mock_response.usage.total_tokens = 350
            
            # Setup mock client
            mock_client = Mock()
            mock_client.chat.completions.create.return_value = mock_response
            mock_openai.return_value = mock_client
            
            # Import services
            from services.openrouter_client import OpenRouterClient, OpenRouterConfig
            from services.nlp_parser import ItineraryNLPParser
            
            # Create parser
            config = OpenRouterConfig(api_key="test-key")
            openrouter_client = OpenRouterClient(config)
            
            mock_api_client = Mock()
            mock_api_client.validate_itinerary.return_value = {'valid': True}
            
            parser = ItineraryNLPParser(openrouter_client, mock_api_client)
            
            # Test parsing
            test_text = "Business trip to NYC next Monday. United flight UA325 from SFO at 8am."
            result = parser.parse(test_text)
            
            # Validate result
            assert result['success'] == True, f"Parsing should succeed, got: {result.get('error')}"
            print("✅ Parsing returns success")
            
            data = result['data']
            assert 'title' in data, "Result should contain title"
            assert 'travelers' in data, "Result should contain travelers"
            assert 'segments' in data, "Result should contain segments"
            print("✅ Parsed data has required structure")
            
            # Validate segments
            assert len(data['segments']) > 0, "Should have at least one segment"
            flight_segment = data['segments'][0]
            assert flight_segment['type'] == 'FLIGHT', "First segment should be flight"
            assert 'flight_number' in flight_segment, "Flight segment should have flight number"
            print("✅ Flight segment parsed correctly")
            
            # Test API interaction
            mock_client.chat.completions.create.assert_called_once()
            print("✅ OpenRouter API called correctly")
            
            return True
            
    except Exception as e:
        print(f"❌ Parsing test failed: {e}")
        return False

def test_flask_integration():
    """Test Flask routes with mocked services"""
    print("\n=== Testing Flask Integration ===")
    
    test_env = {
        'OPENROUTER_API_KEY': 'test-key-12345',
        'ENABLE_NLP_PARSING': 'true',
        'FLASK_ENV': 'testing'
    }
    
    try:
        with patch.dict(os.environ, test_env):
            with patch('services.openrouter_client.OpenAI') as mock_openai:
                # Setup mock OpenAI client
                mock_response = Mock()
                mock_response.choices[0].message.content = json.dumps({
                    "title": "Test Trip",
                    "start_date": "2024-08-15",
                    "end_date": "2024-08-17",
                    "travelers": [{"type": "ADULT", "first_name": "John", "last_name": "Doe"}],
                    "segments": []
                })
                mock_response.usage.total_tokens = 100
                
                mock_client = Mock()
                mock_client.chat.completions.create.return_value = mock_response
                mock_openai.return_value = mock_client
                
                # Create app and test
                from app import create_app
                app = create_app('testing')
                
                with app.test_client() as client:
                    # Mock the API client in the app
                    app.api_client.validate_itinerary = Mock(return_value={'valid': True})
                    app.api_client.create_itinerary = Mock(return_value={'success': True, 'id': 'test-123'})
                    
                    # Test parse page loads
                    response = client.get('/nlp/parse')
                    assert response.status_code == 200, "Parse page should load"
                    print("✅ Parse page accessible")
                    
                    # Test AJAX parse endpoint
                    response = client.post('/nlp/api/parse', 
                                         json={'text': 'Weekend trip to Paris July 15-17'},
                                         content_type='application/json')
                    
                    assert response.status_code == 200, f"API parse should succeed, got {response.status_code}"
                    data = response.get_json()
                    assert data.get('success') == True, "API parse should return success"
                    print("✅ AJAX parse endpoint works")
                    
                    # Test form submission (POST to parse)
                    with client.session_transaction() as sess:
                        sess['csrf_token'] = 'test-token'
                    
                    form_data = {
                        'text': 'Business trip to London next week',
                        'csrf_token': 'test-token'
                    }
                    
                    response = client.post('/nlp/parse', data=form_data)
                    # Should either show review page (200) or redirect (302)
                    assert response.status_code in [200, 302], f"Form submission should work, got {response.status_code}"
                    print("✅ Form submission handled correctly")
                    
                    return True
                    
    except Exception as e:
        print(f"❌ Flask integration test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_error_scenarios():
    """Test error handling scenarios"""
    print("\n=== Testing Error Scenarios ===")
    
    try:
        # Test with missing API key
        with patch.dict(os.environ, {'OPENROUTER_API_KEY': ''}, clear=True):
            try:
                from services.openrouter_client import OpenRouterClient
                client = OpenRouterClient()
                assert False, "Should have raised ValueError for missing API key"
            except ValueError:
                print("✅ Missing API key properly detected")
        
        # Test with disabled feature
        with patch.dict(os.environ, {'ENABLE_NLP_PARSING': 'false'}):
            from app import create_app
            app = create_app('testing')
            
            with app.test_client() as client:
                response = client.get('/nlp/parse')
                # Should redirect since feature is disabled
                assert response.status_code in [302, 404], "Should redirect/404 when feature disabled"
                print("✅ Disabled feature handled correctly")
        
        # Test invalid JSON response
        with patch('services.openrouter_client.OpenAI') as mock_openai:
            mock_response = Mock()
            mock_response.choices[0].message.content = "invalid json content"
            
            mock_client = Mock()
            mock_client.chat.completions.create.return_value = mock_response
            mock_openai.return_value = mock_client
            
            from services.openrouter_client import OpenRouterClient, OpenRouterConfig
            
            config = OpenRouterConfig(api_key="test-key")
            client = OpenRouterClient(config)
            
            result = client.parse_itinerary_text("test text")
            assert result['success'] == False, "Invalid JSON should fail"
            assert 'JSON' in result['error'], "Error should mention JSON"
            print("✅ Invalid JSON response handled correctly")
        
        return True
        
    except Exception as e:
        print(f"❌ Error scenario test failed: {e}")
        return False

def run_integration_tests():
    """Run all integration tests"""
    print("🚀 Starting NLP Feature Integration Testing")
    print("=" * 60)
    
    tests = [
        test_web_app_startup,
        test_nlp_service_initialization,
        test_parsing_with_mocked_api,
        test_flask_integration,
        test_error_scenarios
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
    
    # Generate Summary
    print("\n" + "=" * 60)
    print("📋 INTEGRATION TEST SUMMARY")
    print("=" * 60)
    
    for test_name, status in results.items():
        status_icon = "✅" if status == "PASSED" else "❌"
        clean_name = test_name.replace('test_', '').replace('_', ' ').title()
        print(f"{status_icon} {clean_name}: {status}")
    
    print(f"\n🎯 FINAL RESULT: {passed}/{len(tests)} tests passed")
    
    if failed == 0:
        print("\n🎉 ALL INTEGRATION TESTS PASSED!")
        print("\nThe NLP feature is ready for use with the following steps:")
        print("1. Set your OpenRouter API key in .env.local")
        print("2. Start the application: python app.py")
        print("3. Navigate to /nlp/parse to test the feature")
        print("4. Try the sample inputs or create your own")
    else:
        print(f"\n⚠️  {failed} integration test(s) failed.")
        print("Please review the errors above and fix issues before deployment.")
    
    print("=" * 60)
    
    return failed == 0

if __name__ == '__main__':
    success = run_integration_tests()
    sys.exit(0 if success else 1)