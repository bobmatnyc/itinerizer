# Itinerizer Web UI - Pure Python Implementation

A clean, server-side rendered web interface for the Itinerizer Travel Management System, built entirely with Python and Flask.

## Features

- **Pure Python**: No JavaScript frameworks required - server-side rendering with Flask
- **Elegant Design**: Modern UI powered by PicoCSS (classless CSS framework)
- **Developer-Friendly**: Built-in API testing tools and clear architecture
- **Fast & Lightweight**: Minimal dependencies, quick page loads
- **Responsive**: Mobile-first design that works on all devices

## Quick Start

### Prerequisites

- Python 3.7+
- The Itinerizer FastAPI backend running on port 8000

### Installation

1. Navigate to the web UI directory:
```bash
cd web_ui
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Start the development server:
```bash
python app.py
```

4. Open your browser and navigate to:
```
http://localhost:5000
```

## Architecture

### Technology Stack

- **Web Framework**: Flask 3.0
- **Template Engine**: Jinja2
- **CSS Framework**: PicoCSS (via CDN)
- **HTTP Client**: httpx
- **Forms**: Flask-WTF + WTForms
- **Sessions**: Flask-Session

### Directory Structure

```
web_ui/
├── app.py                 # Application entry point
├── config.py              # Configuration management
├── api_client/            # API communication layer
│   ├── client.py          # Main API client
│   └── exceptions.py      # Custom exceptions
├── routes/                # Flask blueprints
│   ├── main.py           # Dashboard & home
│   ├── itineraries.py    # Itinerary CRUD
│   ├── segments.py       # Segment management
│   ├── travelers.py      # Traveler management
│   ├── analytics.py      # Analytics dashboard
│   └── api_tester.py     # API testing interface
├── templates/             # Jinja2 templates
│   ├── base.html         # Base layout
│   ├── main/             # Main pages
│   ├── itineraries/      # Itinerary pages
│   ├── analytics/        # Analytics views
│   └── api_tester/       # API tester interface
└── static/               # Static assets (minimal)
```

## Configuration

### Environment Variables

Create a `.env` file in the project root:

```env
# Flask Configuration
FLASK_ENV=development
SECRET_KEY=your-secret-key-here

# API Configuration
API_BASE_URL=http://localhost:8000

# Optional
SESSION_TYPE=filesystem
THEME=light
```

### Configuration Classes

- `DevelopmentConfig`: Debug mode enabled, auto-reload templates
- `ProductionConfig`: Optimized for production deployment
- `TestingConfig`: For running tests

## Features Overview

### 1. Dashboard
- Overview metrics
- Recent itineraries
- Quick actions
- Status distribution

### 2. Itinerary Management
- List view with pagination
- Create/Edit forms
- Detail view with segments
- Timeline visualization
- Export options

### 3. API Tester
- Interactive endpoint explorer
- Request builder
- Response viewer
- Syntax highlighting

### 4. Analytics
- System-wide statistics
- Travel patterns
- Financial summaries
- Export capabilities

## Development

### Running in Development Mode

```bash
# Enable debug mode and auto-reload
FLASK_ENV=development python app.py
```

### Running Tests

```bash
pytest tests/
```

### Production Deployment

Use Gunicorn for production:

```bash
gunicorn -w 4 -b 0.0.0.0:5000 "app:create_app()"
```

## API Integration

The web UI communicates with the FastAPI backend through the `ItinerizerAPIClient`:

```python
from api_client import ItinerizerAPIClient

# Initialize client
client = ItinerizerAPIClient(base_url="http://localhost:8000")

# Fetch itineraries
response = client.get_itineraries(limit=10)

# Create new itinerary
new_itinerary = client.create_itinerary(data)
```

## Customization

### Themes

Toggle between light and dark themes:
- Set `THEME` in config
- Or use browser preference with `THEME=auto`

### Styling

Custom CSS can be added to override PicoCSS defaults:
- Edit `static/css/custom.css`
- Minimal overrides recommended

### Templates

Extend base templates for consistent layout:
```html
{% extends "base.html" %}

{% block content %}
    <!-- Your content here -->
{% endblock %}
```

## Security Considerations

- CSRF protection enabled via Flask-WTF
- Session cookies are httponly and secure (in production)
- Input validation on all forms
- Output escaping in templates (automatic with Jinja2)

## Performance

- Server-side rendering for fast initial loads
- Template caching in production
- Minimal JavaScript (optional enhancements only)
- CDN-hosted CSS (PicoCSS)
- Efficient pagination

## Browser Support

- Chrome/Edge (latest)
- Firefox (latest)
- Safari (latest)
- Mobile browsers

## Troubleshooting

### API Connection Error
- Ensure FastAPI backend is running on port 8000
- Check `API_BASE_URL` in configuration
- Verify network connectivity

### Session Issues
- Clear browser cookies
- Check session storage permissions
- Verify `SECRET_KEY` is set

### Template Not Found
- Ensure templates directory structure is correct
- Check blueprint registration in `app.py`

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

Part of the Itinerizer Travel Management System

## Support

For issues or questions, please refer to the main Itinerizer documentation or create an issue in the repository.