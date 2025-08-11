"""
Routes for API testing interface
"""

import json
import logging
from flask import Blueprint, render_template, request, current_app

logger = logging.getLogger(__name__)

api_tester_bp = Blueprint('api_tester', __name__)


@api_tester_bp.route('/')
def index():
    """API Tester main interface"""
    # Define available endpoints for testing
    endpoints = {
        'Itineraries': [
            {'method': 'GET', 'path': '/api/v1/itineraries', 'description': 'List all itineraries'},
            {'method': 'POST', 'path': '/api/v1/itineraries', 'description': 'Create new itinerary'},
            {'method': 'GET', 'path': '/api/v1/itineraries/{id}', 'description': 'Get itinerary by ID'},
            {'method': 'PUT', 'path': '/api/v1/itineraries/{id}', 'description': 'Update itinerary'},
            {'method': 'DELETE', 'path': '/api/v1/itineraries/{id}', 'description': 'Delete itinerary'},
        ],
        'Segments': [
            {'method': 'GET', 'path': '/api/v1/itineraries/{id}/segments', 'description': 'List segments'},
            {'method': 'POST', 'path': '/api/v1/itineraries/{id}/segments', 'description': 'Add segment'},
        ],
        'Analytics': [
            {'method': 'GET', 'path': '/api/v1/analytics/summary', 'description': 'System analytics'},
        ]
    }
    
    return render_template('api_tester/index.html', endpoints=endpoints)