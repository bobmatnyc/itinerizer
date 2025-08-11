"""
Main routes for dashboard and home pages
"""

import logging
from flask import Blueprint, render_template, current_app, flash

from api_client.exceptions import APIError, APIConnectionError

logger = logging.getLogger(__name__)

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def index():
    """Landing page"""
    return render_template('main/index.html')


@main_bp.route('/dashboard')
def dashboard():
    """Main dashboard with overview"""
    try:
        # Get API client from app context
        api = current_app.api_client
        
        # Fetch recent itineraries
        itineraries_response = api.get_itineraries(limit=5, summary_only=True)
        recent_itineraries = []
        if itineraries_response.get('success'):
            recent_itineraries = itineraries_response.get('data', [])
        
        # Fetch system analytics
        analytics = {}
        try:
            analytics_response = api.get_system_analytics()
            if analytics_response.get('success'):
                analytics = analytics_response.get('data', {})
        except:
            # Analytics might not be available
            pass
        
        # Calculate dashboard metrics
        metrics = {
            'total_itineraries': analytics.get('total_itineraries', 0),
            'active_itineraries': sum(
                1 for status, count in analytics.get('status_breakdown', {}).items()
                if status in ['PLANNED', 'CONFIRMED', 'IN_PROGRESS']
            ),
            'completed_itineraries': analytics.get('status_breakdown', {}).get('COMPLETED', 0),
            'total_value': analytics.get('total_value', 0),
            'currencies': analytics.get('currencies', [])
        }
        
        return render_template('main/dashboard.html',
                             recent_itineraries=recent_itineraries,
                             metrics=metrics,
                             analytics=analytics)
    
    except APIConnectionError:
        flash('Unable to connect to the API server. Please ensure it is running.', 'error')
        return render_template('main/dashboard.html',
                             recent_itineraries=[],
                             metrics={},
                             analytics={})
    
    except Exception as e:
        logger.error(f"Dashboard error: {e}")
        flash('An error occurred loading the dashboard.', 'error')
        return render_template('main/dashboard.html',
                             recent_itineraries=[],
                             metrics={},
                             analytics={})


@main_bp.route('/about')
def about():
    """About page"""
    return render_template('main/about.html')


@main_bp.route('/settings')
def settings():
    """Settings page"""
    # Get current configuration
    config = {
        'api_base_url': current_app.config['API_BASE_URL'],
        'items_per_page': current_app.config['ITEMS_PER_PAGE'],
        'theme': current_app.config.get('THEME', 'light'),
        'enable_analytics': current_app.config.get('ENABLE_ANALYTICS', False),
        'enable_api_tester': current_app.config.get('ENABLE_API_TESTER', False)
    }
    
    return render_template('main/settings.html', config=config)