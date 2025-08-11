#!/usr/bin/env python3
"""
Test the web UI NLP API endpoint with proper session handling
"""

import requests
import json

def test_web_nlp_api():
    """Test the web UI NLP API endpoint"""
    print("=== Testing Web UI NLP API ===")
    
    base_url = "http://localhost:5001"
    session = requests.Session()
    
    # First, get the form to establish a session and get CSRF token if needed
    try:
        print("Getting NLP parse page...")
        response = session.get(f"{base_url}/nlp/parse")
        print(f"Page status: {response.status_code}")
        
        if response.status_code != 200:
            print(f"Error accessing page: {response.status_code}")
            return False
        
        # Test the API endpoint
        print("\nTesting API endpoint...")
        api_data = {
            "text": "Business trip to New York from San Francisco next Monday. Flying United at 8am, staying at Marriott Times Square for 3 nights. Client meeting Tuesday 2pm.",
            "context": {}
        }
        
        api_response = session.post(
            f"{base_url}/nlp/api/parse",
            json=api_data,
            headers={
                'Content-Type': 'application/json',
                'Accept': 'application/json'
            }
        )
        
        print(f"API status: {api_response.status_code}")
        print(f"Response headers: {dict(api_response.headers)}")
        
        if api_response.status_code == 200:
            try:
                result = api_response.json()
                print(f"\n✓ Success: {result.get('success')}")
                if result.get('success'):
                    data = result.get('data', {})
                    print(f"✓ Title: {data.get('title')}")
                    print(f"✓ Segments: {len(data.get('segments', []))}")
                    print(f"✓ Model: {result.get('model_used')}")
                    print(f"✓ Tokens: {result.get('tokens_used')}")
                    return True
                else:
                    print(f"✗ Error: {result.get('error')}")
                    return False
            except json.JSONDecodeError as e:
                print(f"✗ JSON decode error: {e}")
                print(f"Response text: {api_response.text[:500]}...")
                return False
        else:
            print(f"✗ HTTP error: {api_response.status_code}")
            print(f"Response text: {api_response.text[:500]}...")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"✗ Request error: {e}")
        return False

def test_form_submission():
    """Test form-based submission"""
    print("\n=== Testing Form Submission ===")
    
    base_url = "http://localhost:5001"
    session = requests.Session()
    
    try:
        # Get the form page to get CSRF token
        print("Getting form page...")
        form_response = session.get(f"{base_url}/nlp/parse")
        
        if form_response.status_code != 200:
            print(f"Error getting form: {form_response.status_code}")
            return False
        
        # Extract CSRF token if present
        csrf_token = None
        if 'csrf_token' in form_response.text:
            # Simple extraction - in real app you'd parse HTML properly
            import re
            token_match = re.search(r'name="csrf_token"[^>]*value="([^"]+)"', form_response.text)
            if token_match:
                csrf_token = token_match.group(1)
                print(f"Found CSRF token: {csrf_token[:10]}...")
        
        # Submit form data
        form_data = {
            'text': 'Business trip to New York from San Francisco next Monday. Flying United at 8am, staying at Marriott Times Square for 3 nights. Client meeting Tuesday 2pm.',
            'traveler_name': 'John Smith',
            'trip_type': 'BUSINESS',
            'auto_enhance': 'y'
        }
        
        if csrf_token:
            form_data['csrf_token'] = csrf_token
        
        print("Submitting form...")
        submit_response = session.post(
            f"{base_url}/nlp/parse",
            data=form_data,
            allow_redirects=False
        )
        
        print(f"Submit status: {submit_response.status_code}")
        
        if submit_response.status_code in [200, 302]:
            print("✓ Form submission successful")
            if submit_response.status_code == 302:
                print(f"Redirected to: {submit_response.headers.get('Location', 'Unknown')}")
            return True
        else:
            print(f"✗ Form submission failed: {submit_response.status_code}")
            print(f"Response: {submit_response.text[:500]}...")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"✗ Request error: {e}")
        return False

def main():
    """Run web UI tests"""
    print("🌐 Testing Web UI NLP Integration")
    print("=" * 50)
    
    # Test API endpoint
    api_success = test_web_nlp_api()
    
    # Test form submission
    form_success = test_form_submission()
    
    print("\n" + "=" * 50)
    if api_success and form_success:
        print("🎉 All web UI tests passed!")
        return 0
    else:
        print("❌ Some tests failed")
        print(f"API test: {'✓' if api_success else '✗'}")
        print(f"Form test: {'✓' if form_success else '✗'}")
        return 1

if __name__ == '__main__':
    exit(main())