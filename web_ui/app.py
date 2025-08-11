#!/usr/bin/env python3
"""
Itinerizer Web UI - Pure Python Flask Application
A server-side rendered web interface for the Itinerizer Travel Management System
"""

import os
import logging
from datetime import datetime
from pathlib import Path

from flask import Flask, render_template, flash, redirect, url_for
from flask_session import Session
from flask_wtf.csrf import CSRFProtect
from flask_cors import CORS
import pendulum

from config import config


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def create_app(config_name=None):
    """Application factory pattern"""
    
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')
    
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    # Ensure required directories exist
    app.config['SESSION_FILE_DIR'].mkdir(parents=True, exist_ok=True)
    app.config['UPLOAD_FOLDER'].mkdir(parents=True, exist_ok=True)
    
    # Initialize extensions
    Session(app)
    CSRFProtect(app)
    
    # Enable CORS for development
    if app.config.get('CORS_ORIGINS'):
        CORS(app, origins=app.config['CORS_ORIGINS'])
    
    # Initialize API client
    from api_client import ItinerizerAPIClient
    app.api_client = ItinerizerAPIClient(
        base_url=app.config['API_BASE_URL'],
        timeout=app.config['API_TIMEOUT']
    )
    
    # Register blueprints
    register_blueprints(app)
    
    # Register template filters
    register_template_filters(app)
    
    # Register error handlers
    register_error_handlers(app)
    
    # Register context processors
    register_context_processors(app)
    
    logger.info(f"Itinerizer Web UI initialized in {config_name} mode")
    
    return app


def register_blueprints(app):
    """Register all application blueprints"""
    
    from routes.main import main_bp
    from routes.itineraries import itineraries_bp
    from routes.segments import segments_bp
    from routes.travelers import travelers_bp
    from routes.analytics import analytics_bp
    from routes.api_tester import api_tester_bp
    from routes.nlp import nlp_bp
    
    app.register_blueprint(main_bp)
    app.register_blueprint(itineraries_bp, url_prefix='/itineraries')
    app.register_blueprint(segments_bp, url_prefix='/segments')
    app.register_blueprint(travelers_bp, url_prefix='/travelers')
    app.register_blueprint(analytics_bp, url_prefix='/analytics')
    
    # Register NLP blueprint if enabled
    if app.config.get('ENABLE_NLP_PARSING', True):
        app.register_blueprint(nlp_bp, url_prefix='/nlp')
        logger.info("NLP parsing blueprint registered")
    
    if app.config.get('ENABLE_API_TESTER'):
        app.register_blueprint(api_tester_bp, url_prefix='/api-tester')


def register_template_filters(app):
    """Register custom Jinja2 template filters"""
    
    @app.template_filter('format_date')
    def format_date(date_str, format='MMM D, YYYY'):
        """Format date string to human-readable format"""
        if not date_str:
            return ''
        try:
            return pendulum.parse(str(date_str)).format(format)
        except:
            return str(date_str)
    
    @app.template_filter('format_datetime')
    def format_datetime(datetime_str, format='MMM D, YYYY h:mm A'):
        """Format datetime string to human-readable format"""
        if not datetime_str:
            return ''
        try:
            return pendulum.parse(str(datetime_str)).format(format)
        except:
            return str(datetime_str)
    
    @app.template_filter('format_currency')
    def format_currency(amount, currency='USD'):
        """Format currency amount"""
        if amount is None:
            return ''
        return f"{currency} {float(amount):,.2f}"
    
    @app.template_filter('format_duration')
    def format_duration(start_date, end_date):
        """Calculate and format duration between two dates"""
        try:
            start = pendulum.parse(str(start_date))
            end = pendulum.parse(str(end_date))
            days = (end - start).days + 1
            if days == 1:
                return "1 day"
            return f"{days} days"
        except:
            return ""
    
    @app.template_filter('status_color')
    def status_color(status):
        """Return color class for status"""
        status_colors = {
            'DRAFT': 'secondary',
            'PLANNED': 'primary',
            'CONFIRMED': 'success',
            'IN_PROGRESS': 'warning',
            'COMPLETED': 'success',
            'CANCELLED': 'danger',
            'TENTATIVE': 'secondary',
            'WAITLISTED': 'warning'
        }
        return status_colors.get(status, 'secondary')
    
    @app.template_filter('segment_icon')
    def segment_icon(segment_type):
        """Return icon for segment type"""
        icons = {
            'FLIGHT': '✈️',
            'HOTEL': '🏨',
            'CAR_RENTAL': '🚗',
            'TRAIN': '🚂',
            'MEETING': '💼',
            'ACTIVITY': '🎯',
            'TRANSFER': '🚐',
            'CUSTOM': '📍'
        }
        return icons.get(segment_type, '📍')
    
    @app.template_filter('truncate_text')
    def truncate_text(text, length=100):
        """Truncate text to specified length"""
        if not text or len(text) <= length:
            return text
        return text[:length] + '...'


def register_error_handlers(app):
    """Register error handlers"""
    
    @app.errorhandler(404)
    def not_found_error(error):
        return render_template('errors/404.html'), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        logger.error(f"Internal error: {error}")
        return render_template('errors/500.html'), 500
    
    @app.errorhandler(Exception)
    def handle_exception(error):
        logger.error(f"Unhandled exception: {error}")
        if app.config['DEBUG']:
            raise error
        return render_template('errors/500.html'), 500


def register_context_processors(app):
    """Register context processors for templates"""
    
    @app.context_processor
    def inject_globals():
        """Inject global variables into all templates"""
        return {
            'site_name': app.config['SITE_NAME'],
            'site_description': app.config['SITE_DESCRIPTION'],
            'current_year': datetime.now().year,
            'api_base_url': app.config['API_BASE_URL'],
            'enable_analytics': app.config.get('ENABLE_ANALYTICS', False),
            'enable_api_tester': app.config.get('ENABLE_API_TESTER', False),
            'enable_nlp_parsing': app.config.get('ENABLE_NLP_PARSING', True),
            'theme': app.config.get('THEME', 'light')
        }


# Create the application instance
app = create_app()


if __name__ == '__main__':
    # Run the development server
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_ENV') == 'development'
    host = os.environ.get('FLASK_HOST', '0.0.0.0')
    
    logger.info("="*50)
    logger.info("Starting Itinerizer Web UI")
    logger.info("="*50)
    logger.info(f"Host: {host}")
    logger.info(f"Port: {port}")
    logger.info(f"Debug mode: {debug}")
    logger.info(f"API Backend: {app.config['API_BASE_URL']}")
    logger.info(f"Access URLs:")
    logger.info(f"  - http://localhost:{port}")
    logger.info(f"  - http://127.0.0.1:{port}")
    if host == '0.0.0.0':
        logger.info(f"  - http://0.0.0.0:{port}")
    logger.info("="*50)
    
    try:
        app.run(
            host=host,
            port=port,
            debug=debug,
            use_reloader=True,
            threaded=True
        )
    except PermissionError as e:
        logger.error(f"Permission denied when trying to bind to port {port}")
        logger.error(f"Error: {e}")
        logger.error("Try using a different port with: PORT=5001 python app.py")
    except OSError as e:
        logger.error(f"OS error when starting server: {e}")
        if "Address already in use" in str(e):
            logger.error(f"Port {port} is already in use. Try a different port.")
    except Exception as e:
        logger.error(f"Unexpected error starting server: {e}")
        import traceback
        traceback.print_exc()