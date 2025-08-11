"""
Configuration management for Itinerizer Web UI
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
basedir = Path(__file__).parent
load_dotenv(basedir.parent / '.env')
# Load .env.local from parent directory for OpenRouter API keys
load_dotenv(basedir.parent / '.env.local')


class Config:
    """Base configuration"""
    
    # Flask
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    
    # Session
    SESSION_TYPE = 'filesystem'
    SESSION_FILE_DIR = basedir / 'flask_session'
    SESSION_PERMANENT = False
    PERMANENT_SESSION_LIFETIME = 3600
    SESSION_COOKIE_NAME = 'itinerizer_session'
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    
    # API Configuration
    API_BASE_URL = os.environ.get('API_BASE_URL', 'http://localhost:8001')
    API_TIMEOUT = 30
    API_VERSION = 'v1'
    
    # Pagination
    ITEMS_PER_PAGE = 20
    MAX_ITEMS_PER_PAGE = 100
    
    # File uploads
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    UPLOAD_FOLDER = basedir / 'uploads'
    ALLOWED_EXTENSIONS = {'json', 'csv', 'txt'}
    
    # UI Settings
    SITE_NAME = 'Itinerizer'
    SITE_DESCRIPTION = 'Travel Itinerary Management System'
    THEME = 'light'  # 'light', 'dark', or 'auto'
    
    # Feature Flags
    ENABLE_API_TESTER = True
    ENABLE_ANALYTICS = True
    ENABLE_EXPORT = True
    ENABLE_NLP_PARSING = os.environ.get('ENABLE_NLP_PARSING', 'true').lower() == 'true'
    
    # OpenRouter Configuration
    OPENROUTER_API_KEY = os.environ.get('OPENROUTER_API_KEY')
    OPENROUTER_BASE_URL = os.environ.get('OPENROUTER_BASE_URL', 'https://openrouter.ai/api/v1')
    OPENROUTER_MODEL = os.environ.get('OPENROUTER_MODEL', 'openai/gpt-4o')
    OPENROUTER_TIMEOUT = int(os.environ.get('OPENROUTER_TIMEOUT', '60'))
    OPENROUTER_MAX_TOKENS = int(os.environ.get('OPENROUTER_MAX_TOKENS', '4000'))
    OPENROUTER_TEMPERATURE = float(os.environ.get('OPENROUTER_TEMPERATURE', '0.7'))
    OPENROUTER_RATE_LIMIT = int(os.environ.get('OPENROUTER_RATE_LIMIT', '10'))
    

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    TESTING = False
    WTF_CSRF_ENABLED = True
    
    # Development-specific settings
    TEMPLATES_AUTO_RELOAD = True
    SEND_FILE_MAX_AGE_DEFAULT = 0
    
    # Ensure proper localhost access
    SERVER_NAME = None  # Allow all hosts in development
    APPLICATION_ROOT = '/'
    
    # CORS settings for development
    CORS_ORIGINS = ['http://localhost:5000', 'http://127.0.0.1:5000', 'http://0.0.0.0:5000']
    

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    TESTING = False
    
    # Production session handling
    SESSION_TYPE = os.environ.get('SESSION_TYPE', 'filesystem')
    
    # Security
    SESSION_COOKIE_SECURE = True
    WTF_CSRF_TIME_LIMIT = None
    
    # Performance
    SEND_FILE_MAX_AGE_DEFAULT = 31536000  # 1 year
    

class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    DEBUG = True
    
    # Disable CSRF for testing
    WTF_CSRF_ENABLED = False
    
    # Use in-memory session
    SESSION_TYPE = 'null'
    
    # Test API endpoint
    API_BASE_URL = 'http://localhost:8001'
    

# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}