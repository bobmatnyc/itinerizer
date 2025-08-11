# Natural Language Parsing Feature for Itinerizer

## Overview
This feature allows users to create structured itineraries from natural language descriptions using OpenRouter's GPT-4 API. Users can simply describe their travel plans in plain English, and the system will automatically extract and structure the information into a valid itinerary.

## Setup Instructions

### 1. Configure OpenRouter API Key
Edit the `.env.local` file in the `/web_ui` directory and add your OpenRouter API key:

```bash
OPENROUTER_API_KEY=your_actual_api_key_here
```

You can get an API key from: https://openrouter.ai/

### 2. Install Dependencies
```bash
cd web_ui
pip install -r requirements.txt
```

### 3. Start the Web UI
```bash
python app.py
```

## Features

### Core Functionality
- **Natural Language Input**: Describe your trip in plain English
- **AI-Powered Parsing**: Uses GPT-4 to extract structured data
- **Smart Extraction**: Automatically identifies:
  - Dates and times
  - Flight numbers and airlines
  - Hotels and accommodations
  - Meetings and appointments
  - Activities and tours
  - Traveler information

### User Interface
- **Parse Page** (`/nlp/parse`): Main interface for entering trip descriptions
- **Review Page**: Review and edit parsed data before creating itinerary
- **Examples Page** (`/nlp/examples`): View sample inputs and best practices
- **AJAX API**: Real-time parsing preview without page reload

### Advanced Features
- **Context-Aware Parsing**: Considers user preferences and defaults
- **AI Enhancements**: Optional suggestions for activities and improvements
- **Partial Parsing**: Add segments to existing itineraries via text
- **Validation**: Automatic validation against Pydantic models

## Usage Example

### Input Text:
```
I'm planning a business trip to New York from San Francisco next Monday. 
Flying out on United flight UA325 at 8am, returning Friday evening on UA890. 
Staying at the Marriott Times Square. I have client meetings on Tuesday at 2pm 
and Wednesday at 10am at their office on 5th Avenue.
```

### Parsed Output:
- **Title**: Business Trip to New York
- **Dates**: Automatically calculated based on "next Monday" and "Friday"
- **Travelers**: Default adult traveler created
- **Segments**:
  - Flight: UA325 (SFO → NYC) Monday 8am
  - Hotel: Marriott Times Square (Check-in Monday, Check-out Friday)
  - Meeting: Client meeting Tuesday 2pm on 5th Avenue
  - Meeting: Client meeting Wednesday 10am on 5th Avenue
  - Flight: UA890 (NYC → SFO) Friday evening

## API Endpoints

### Web Routes
- `GET /nlp/parse` - Display parsing form
- `POST /nlp/parse` - Process and parse text
- `POST /nlp/review` - Review and submit parsed data
- `GET /nlp/examples` - View example inputs

### AJAX API
- `POST /nlp/api/parse` - Parse text via AJAX
- `POST /nlp/api/enhance/<itinerary_id>` - Get AI suggestions
- `POST /nlp/api/add-segments/<itinerary_id>` - Add segments via text

## Configuration Options

In `.env.local`:
```bash
# Required
OPENROUTER_API_KEY=your_key_here

# Optional (with defaults)
OPENROUTER_MODEL=openai/gpt-4o          # or gpt-4-turbo
OPENROUTER_TIMEOUT=60                   # seconds
OPENROUTER_MAX_TOKENS=4000              # max response tokens
OPENROUTER_TEMPERATURE=0.7              # 0-1, higher = more creative
OPENROUTER_RATE_LIMIT=10                # requests per minute
ENABLE_NLP_PARSING=true                 # enable/disable feature
```

## Architecture

### Components
1. **OpenRouterClient** (`services/openrouter_client.py`)
   - Handles API communication with OpenRouter
   - Manages authentication and rate limiting

2. **ItineraryNLPParser** (`services/nlp_parser.py`)
   - Core parsing logic and prompt engineering
   - Pattern extraction and validation
   - Post-processing and enhancement

3. **NLP Blueprint** (`routes/nlp.py`)
   - Flask routes and form handling
   - Template rendering and AJAX endpoints

4. **Templates** (`templates/nlp/`)
   - `parse.html` - Main input form
   - `review.html` - Review parsed data
   - `examples.html` - Usage examples

## Error Handling
- Missing API key detection with helpful error messages
- Validation errors displayed with field-specific feedback
- Graceful fallback for parsing failures
- Token usage tracking and display

## Security Considerations
- API keys stored in `.env.local` (not committed to git)
- CSRF protection on all forms
- Input sanitization and validation
- Rate limiting to prevent API abuse

## Testing the Feature

1. Navigate to `/nlp/parse` or click "AI Parse" in the navigation
2. Enter a natural language description of your trip
3. Click "Preview Parse" to see a quick preview
4. Click "Parse with AI" for full parsing
5. Review the extracted data
6. Make any necessary edits
7. Click "Create Itinerary" to save

## Troubleshooting

### Common Issues:
1. **"OpenRouter API key not configured"**
   - Ensure `.env.local` exists and contains `OPENROUTER_API_KEY`

2. **"Failed to parse itinerary"**
   - Check that your text contains travel-related information
   - Ensure minimum 20 characters of input

3. **"Validation failed"**
   - Review the specific validation errors shown
   - Ensure dates are logical (end after start)
   - Check that at least one traveler exists

## Future Enhancements
- Support for multiple languages
- Voice input capability
- Integration with calendar systems
- Automatic price estimation
- Real-time collaboration features