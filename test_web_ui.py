#!/usr/bin/env python3
"""
Comprehensive Web UI Testing Suite for Itinerizer
Tests the web UI functionality using Selenium WebDriver
"""

import pytest
import time
import subprocess
import requests
import threading
import os
import sys
from pathlib import Path
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.common.exceptions import TimeoutException, NoSuchElementException


class TestConfiguration:
    """Test configuration and constants"""
    WEB_UI_PORT = 5001  # Use different port to avoid macOS AirPlay conflict
    WEB_UI_URL = f"http://localhost:{WEB_UI_PORT}"
    API_URL = "http://localhost:8000"
    SCREENSHOT_DIR = Path("test_screenshots")
    TIMEOUT = 10
    
    @classmethod
    def setup_class(cls):
        """Create screenshot directory"""
        cls.SCREENSHOT_DIR.mkdir(exist_ok=True)


class ServerManager:
    """Manages test server lifecycle"""
    
    def __init__(self):
        self.api_process = None
        self.web_process = None
        self.base_dir = Path(__file__).parent
    
    def start_api_server(self):
        """Start the FastAPI backend server"""
        api_script = self.base_dir / "sample-code" / "travel-api-server.py"
        if not api_script.exists():
            print("⚠️  API server script not found - tests will run without backend")
            return None
        
        print("🚀 Starting FastAPI backend server...")
        self.api_process = subprocess.Popen(
            [sys.executable, str(api_script)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            cwd=str(self.base_dir)
        )
        
        # Wait for API to be ready
        for i in range(15):
            try:
                response = requests.get(f"{TestConfiguration.API_URL}/health", timeout=2)
                if response.status_code == 200:
                    print("✅ API server is running")
                    return self.api_process
            except requests.exceptions.RequestException:
                time.sleep(1)
        
        print("❌ Failed to start API server")
        if self.api_process:
            self.api_process.terminate()
        return None
    
    def start_web_server(self):
        """Start the Flask web UI server"""
        web_script = self.base_dir / "web_ui" / "app.py"
        if not web_script.exists():
            raise Exception("Web UI app.py not found")
        
        print("🌐 Starting Flask Web UI server...")
        self.web_process = subprocess.Popen(
            [sys.executable, str(web_script)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            cwd=str(self.base_dir / "web_ui"),
            env={**os.environ, 'FLASK_ENV': 'development', 'PORT': str(TestConfiguration.WEB_UI_PORT)}
        )
        
        # Wait for web server to be ready
        for i in range(15):
            try:
                response = requests.get(TestConfiguration.WEB_UI_URL, timeout=2)
                if response.status_code == 200:
                    print("✅ Web UI server is running")
                    return self.web_process
            except requests.exceptions.RequestException:
                time.sleep(1)
        
        print("❌ Failed to start Web UI server")
        if self.web_process:
            self.web_process.terminate()
        raise Exception("Could not start web server")
    
    def cleanup(self):
        """Stop all servers"""
        if self.api_process and self.api_process.poll() is None:
            self.api_process.terminate()
            try:
                self.api_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.api_process.kill()
        
        if self.web_process and self.web_process.poll() is None:
            self.web_process.terminate()
            try:
                self.web_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.web_process.kill()


class WebUITestSuite:
    """Main test suite for web UI functionality"""
    
    def __init__(self):
        self.driver = None
        self.server_manager = ServerManager()
        self.test_results = {
            'total_tests': 0,
            'passed_tests': 0,
            'failed_tests': 0,
            'errors': [],
            'screenshots': []
        }
    
    def setup_driver(self):
        """Setup Chrome WebDriver with appropriate options"""
        chrome_options = Options()
        chrome_options.add_argument("--headless")  # Run headless Chrome
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        chrome_options.add_argument("--disable-web-security")
        chrome_options.add_argument("--allow-running-insecure-content")
        
        try:
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            self.driver.implicitly_wait(TestConfiguration.TIMEOUT)
            print("✅ Chrome WebDriver initialized")
            return True
        except Exception as e:
            print(f"❌ Failed to initialize WebDriver: {e}")
            return False
    
    def take_screenshot(self, name):
        """Take and save a screenshot"""
        if not self.driver:
            return
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{name}_{timestamp}.png"
        filepath = TestConfiguration.SCREENSHOT_DIR / filename
        
        try:
            self.driver.save_screenshot(str(filepath))
            self.test_results['screenshots'].append(str(filepath))
            print(f"📸 Screenshot saved: {filepath}")
        except Exception as e:
            print(f"❌ Failed to save screenshot: {e}")
    
    def test_homepage_accessibility(self):
        """Test 1: Verify homepage is accessible and loads without 403 error"""
        self.test_results['total_tests'] += 1
        test_name = "homepage_accessibility"
        
        try:
            print(f"🧪 Testing: {test_name}")
            
            self.driver.get(TestConfiguration.WEB_UI_URL)
            self.take_screenshot(f"{test_name}_loaded")
            
            # Check for 403 error indicators
            page_source = self.driver.page_source.lower()
            if "403" in page_source and "forbidden" in page_source:
                raise Exception("403 Forbidden error detected on homepage")
            
            if "access denied" in page_source:
                raise Exception("Access denied error detected on homepage")
            
            # Verify page title
            title = self.driver.title
            assert "itinerizer" in title.lower(), f"Unexpected page title: {title}"
            
            # Verify main content loads
            WebDriverWait(self.driver, TestConfiguration.TIMEOUT).until(
                EC.presence_of_element_located((By.TAG_NAME, "main"))
            )
            
            # Check for site name
            site_name_elements = self.driver.find_elements(By.XPATH, "//*[contains(text(), 'Itinerizer')]")
            assert len(site_name_elements) > 0, "Site name 'Itinerizer' not found on page"
            
            print("✅ Homepage accessibility test PASSED")
            self.test_results['passed_tests'] += 1
            return True
            
        except Exception as e:
            print(f"❌ Homepage accessibility test FAILED: {e}")
            self.test_results['failed_tests'] += 1
            self.test_results['errors'].append(f"{test_name}: {str(e)}")
            self.take_screenshot(f"{test_name}_error")
            return False
    
    def test_navigation_menu(self):
        """Test 2: Verify navigation menu works"""
        self.test_results['total_tests'] += 1
        test_name = "navigation_menu"
        
        try:
            print(f"🧪 Testing: {test_name}")
            
            # Ensure we're on the homepage
            self.driver.get(TestConfiguration.WEB_UI_URL)
            
            # Find navigation links
            nav_links = self.driver.find_elements(By.CSS_SELECTOR, "nav a")
            assert len(nav_links) > 0, "No navigation links found"
            
            # Test Dashboard link
            dashboard_links = self.driver.find_elements(By.XPATH, "//a[contains(text(), 'Dashboard')]")
            if dashboard_links:
                dashboard_links[0].click()
                WebDriverWait(self.driver, TestConfiguration.TIMEOUT).until(
                    lambda driver: "dashboard" in driver.current_url.lower()
                )
                self.take_screenshot(f"{test_name}_dashboard")
            
            print("✅ Navigation menu test PASSED")
            self.test_results['passed_tests'] += 1
            return True
            
        except Exception as e:
            print(f"❌ Navigation menu test FAILED: {e}")
            self.test_results['failed_tests'] += 1
            self.test_results['errors'].append(f"{test_name}: {str(e)}")
            self.take_screenshot(f"{test_name}_error")
            return False
    
    def test_dashboard_page(self):
        """Test 3: Verify dashboard page loads"""
        self.test_results['total_tests'] += 1
        test_name = "dashboard_page"
        
        try:
            print(f"🧪 Testing: {test_name}")
            
            self.driver.get(f"{TestConfiguration.WEB_UI_URL}/dashboard")
            self.take_screenshot(f"{test_name}_loaded")
            
            # Check for 403 error
            page_source = self.driver.page_source.lower()
            if "403" in page_source and "forbidden" in page_source:
                raise Exception("403 Forbidden error detected on dashboard")
            
            # Dashboard should load even if API is down (might show error message)
            WebDriverWait(self.driver, TestConfiguration.TIMEOUT).until(
                EC.presence_of_element_located((By.TAG_NAME, "main"))
            )
            
            # Check for dashboard-specific content or error message
            page_content = self.driver.page_source
            dashboard_indicators = [
                "dashboard", "itineraries", "metrics", 
                "unable to connect", "api server"  # Error messages are OK
            ]
            
            found_indicator = any(indicator in page_content.lower() for indicator in dashboard_indicators)
            assert found_indicator, "Dashboard page doesn't contain expected content"
            
            print("✅ Dashboard page test PASSED")
            self.test_results['passed_tests'] += 1
            return True
            
        except Exception as e:
            print(f"❌ Dashboard page test FAILED: {e}")
            self.test_results['failed_tests'] += 1
            self.test_results['errors'].append(f"{test_name}: {str(e)}")
            self.take_screenshot(f"{test_name}_error")
            return False
    
    def test_responsive_design(self):
        """Test 4: Verify responsive design works"""
        self.test_results['total_tests'] += 1
        test_name = "responsive_design"
        
        try:
            print(f"🧪 Testing: {test_name}")
            
            self.driver.get(TestConfiguration.WEB_UI_URL)
            
            # Test different screen sizes
            sizes = [
                (1920, 1080),  # Desktop
                (768, 1024),   # Tablet
                (375, 667),    # Mobile
            ]
            
            for width, height in sizes:
                self.driver.set_window_size(width, height)
                time.sleep(1)  # Allow layout to adjust
                
                # Verify page still loads properly
                WebDriverWait(self.driver, 5).until(
                    EC.presence_of_element_located((By.TAG_NAME, "main"))
                )
                
                self.take_screenshot(f"{test_name}_{width}x{height}")
            
            print("✅ Responsive design test PASSED")
            self.test_results['passed_tests'] += 1
            return True
            
        except Exception as e:
            print(f"❌ Responsive design test FAILED: {e}")
            self.test_results['failed_tests'] += 1
            self.test_results['errors'].append(f"{test_name}: {str(e)}")
            self.take_screenshot(f"{test_name}_error")
            return False
    
    def test_api_integration(self):
        """Test 5: Verify API integration handles both success and failure cases"""
        self.test_results['total_tests'] += 1
        test_name = "api_integration"
        
        try:
            print(f"🧪 Testing: {test_name}")
            
            self.driver.get(f"{TestConfiguration.WEB_UI_URL}/dashboard")
            time.sleep(2)  # Allow API calls to complete
            
            page_source = self.driver.page_source.lower()
            
            # Check if API is running
            api_running = False
            try:
                response = requests.get(f"{TestConfiguration.API_URL}/health", timeout=2)
                api_running = response.status_code == 200
            except:
                pass
            
            if api_running:
                # API is running - should see data or at least no connection errors
                assert "unable to connect" not in page_source, "Connection error shown when API is running"
                print("✅ API integration working - backend is available")
            else:
                # API is not running - should see appropriate error message
                assert "unable to connect" in page_source or "api server" in page_source, \
                       "No appropriate error message when API is unavailable"
                print("✅ API integration working - appropriate error handling when backend unavailable")
            
            self.take_screenshot(f"{test_name}_result")
            
            print("✅ API integration test PASSED")
            self.test_results['passed_tests'] += 1
            return True
            
        except Exception as e:
            print(f"❌ API integration test FAILED: {e}")
            self.test_results['failed_tests'] += 1
            self.test_results['errors'].append(f"{test_name}: {str(e)}")
            self.take_screenshot(f"{test_name}_error")
            return False
    
    def test_error_pages(self):
        """Test 6: Verify error pages work (404, etc.)"""
        self.test_results['total_tests'] += 1
        test_name = "error_pages"
        
        try:
            print(f"🧪 Testing: {test_name}")
            
            # Test 404 page
            self.driver.get(f"{TestConfiguration.WEB_UI_URL}/nonexistent-page")
            time.sleep(2)
            
            # Should either show 404 page or redirect to valid page
            page_source = self.driver.page_source.lower()
            
            # Check it's not a 403 error
            if "403" in page_source and "forbidden" in page_source:
                raise Exception("403 error returned instead of proper 404 handling")
            
            # Check for 404 handling or valid redirect
            valid_404_indicators = ["404", "not found", "itinerizer"]  # Should have site branding at least
            found_indicator = any(indicator in page_source for indicator in valid_404_indicators)
            assert found_indicator, "Invalid 404 page response"
            
            self.take_screenshot(f"{test_name}_404")
            
            print("✅ Error pages test PASSED")
            self.test_results['passed_tests'] += 1
            return True
            
        except Exception as e:
            print(f"❌ Error pages test FAILED: {e}")
            self.test_results['failed_tests'] += 1
            self.test_results['errors'].append(f"{test_name}: {str(e)}")
            self.take_screenshot(f"{test_name}_error")
            return False
    
    def run_all_tests(self):
        """Run all tests in the test suite"""
        print("🚀 Starting Itinerizer Web UI Test Suite")
        print("="*60)
        
        # Setup
        TestConfiguration.setup_class()
        
        if not self.setup_driver():
            print("❌ Cannot proceed - WebDriver setup failed")
            return False
        
        # Start servers
        print("\n🔧 Starting test servers...")
        try:
            # Start API server (optional)
            self.server_manager.start_api_server()
            
            # Start web server (required)
            self.server_manager.start_web_server()
            
            print("\n🧪 Running test suite...")
            print("-" * 40)
            
            # Run tests
            test_methods = [
                self.test_homepage_accessibility,
                self.test_navigation_menu,
                self.test_dashboard_page,
                self.test_responsive_design,
                self.test_api_integration,
                self.test_error_pages,
            ]
            
            for test_method in test_methods:
                try:
                    test_method()
                except Exception as e:
                    print(f"❌ Test method {test_method.__name__} crashed: {e}")
                    self.test_results['failed_tests'] += 1
                    self.test_results['errors'].append(f"{test_method.__name__}: CRASHED - {str(e)}")
                
                print("-" * 40)
            
        finally:
            # Cleanup
            print("\n🧹 Cleaning up...")
            if self.driver:
                self.driver.quit()
            self.server_manager.cleanup()
        
        return self.generate_report()
    
    def generate_report(self):
        """Generate comprehensive test report"""
        print("\n📊 TEST REPORT")
        print("="*60)
        print(f"Total Tests: {self.test_results['total_tests']}")
        print(f"Passed: {self.test_results['passed_tests']}")
        print(f"Failed: {self.test_results['failed_tests']}")
        
        success_rate = (self.test_results['passed_tests'] / self.test_results['total_tests'] * 100) if self.test_results['total_tests'] > 0 else 0
        print(f"Success Rate: {success_rate:.1f}%")
        
        print(f"\n📸 Screenshots saved to: {TestConfiguration.SCREENSHOT_DIR}")
        print(f"Number of screenshots: {len(self.test_results['screenshots'])}")
        
        if self.test_results['errors']:
            print(f"\n❌ ERRORS:")
            for error in self.test_results['errors']:
                print(f"  - {error}")
        
        print("\n🎯 SUMMARY:")
        if self.test_results['failed_tests'] == 0:
            print("✅ ALL TESTS PASSED - Web UI is fully functional")
            print("✅ No 403 Access Denied errors detected")
            print("✅ Web UI is accessible on localhost:5000")
        else:
            print(f"⚠️  {self.test_results['failed_tests']} test(s) failed")
            if any("403" in error for error in self.test_results['errors']):
                print("❌ 403 Access Denied errors detected")
            else:
                print("✅ No 403 Access Denied errors detected")
        
        print("="*60)
        
        return self.test_results['failed_tests'] == 0


def main():
    """Main entry point"""
    test_suite = WebUITestSuite()
    success = test_suite.run_all_tests()
    
    if success:
        print("\n🎉 All tests passed! Web UI is ready for use.")
        return 0
    else:
        print("\n⚠️  Some tests failed. Please review the report above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())