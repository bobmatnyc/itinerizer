#!/usr/bin/env python3
"""
Test script to verify the package structure is working correctly.
"""

import sys
import os

# Add src to path for testing
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_imports():
    """Test that all imports work correctly."""
    print("Testing imports...")
    
    try:
        # Test main package import
        import itinerizer
        print("  ✓ Main package import successful")
        
        # Test version
        from itinerizer import __version__
        print(f"  ✓ Version: {__version__}")
        
        # Test models
        from itinerizer import (
            Itinerary, Traveler, Location, 
            FlightSegment, HotelSegment
        )
        print("  ✓ Model imports successful")
        
        # Test manager
        from itinerizer import ItineraryManager
        print("  ✓ Manager import successful")
        
        # Test storage
        from itinerizer import JSONItineraryStore
        print("  ✓ Storage import successful")
        
        # Test validation
        from itinerizer import ItineraryValidator, ValidationResult
        print("  ✓ Validation imports successful")
        
        # Test server (optional)
        try:
            from itinerizer.server import create_app
            print("  ✓ Server module import successful")
        except ImportError as e:
            print(f"  ⚠ Server module not available (optional): {e}")
        
        print("\n✅ All imports successful!")
        return True
        
    except ImportError as e:
        print(f"\n❌ Import failed: {e}")
        return False


def test_basic_functionality():
    """Test basic functionality."""
    print("\nTesting basic functionality...")
    
    try:
        from datetime import date
        from itinerizer import ItineraryManager, Traveler, TravelerType
        
        # Create manager
        manager = ItineraryManager()
        print("  ✓ Manager created")
        
        # Create traveler
        traveler = Traveler(
            type=TravelerType.ADULT,
            first_name="Test",
            last_name="User",
            email="test@example.com"
        )
        print("  ✓ Traveler created")
        
        # Create itinerary
        itinerary = manager.create_itinerary(
            title="Test Trip",
            start_date=date(2025, 6, 1),
            end_date=date(2025, 6, 7),
            travelers=[traveler]
        )
        print(f"  ✓ Itinerary created with ID: {itinerary.id}")
        
        # Load itinerary
        loaded = manager.get_itinerary(itinerary.id)
        assert loaded is not None
        assert loaded.title == "Test Trip"
        print("  ✓ Itinerary loaded successfully")
        
        # Delete itinerary
        deleted = manager.delete_itinerary(itinerary.id)
        assert deleted is True
        print("  ✓ Itinerary deleted")
        
        print("\n✅ Basic functionality test passed!")
        return True
        
    except Exception as e:
        print(f"\n❌ Functionality test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all tests."""
    print("=" * 60)
    print("ITINERIZER PACKAGE STRUCTURE TEST")
    print("=" * 60)
    
    all_passed = True
    
    # Test imports
    if not test_imports():
        all_passed = False
    
    # Test functionality
    if not test_basic_functionality():
        all_passed = False
    
    print("\n" + "=" * 60)
    if all_passed:
        print("✅ ALL TESTS PASSED!")
    else:
        print("❌ SOME TESTS FAILED")
    print("=" * 60)
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())