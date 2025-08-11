"""
Routes package for Itinerizer Web UI
"""

from .main import main_bp
from .itineraries import itineraries_bp
from .segments import segments_bp
from .travelers import travelers_bp
from .analytics import analytics_bp
from .api_tester import api_tester_bp

__all__ = [
    'main_bp',
    'itineraries_bp',
    'segments_bp',
    'travelers_bp',
    'analytics_bp',
    'api_tester_bp'
]