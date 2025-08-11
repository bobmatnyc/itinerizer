"""
Natural Language Processing routes for parsing itinerary text
"""

import os
import json
import logging
from flask import Blueprint, render_template, request, jsonify, flash, redirect, url_for, current_app
from flask_wtf import FlaskForm
from wtforms import TextAreaField, StringField, SelectField, BooleanField, HiddenField
from wtforms.validators import DataRequired, Length, Optional

from services import ItineraryNLPParser, OpenRouterClient
from api_client.exceptions import APIError, APIValidationError

logger = logging.getLogger(__name__)

# Create blueprint
nlp_bp = Blueprint('nlp', __name__)


class NLPParseForm(FlaskForm):
    """Form for natural language itinerary input"""
    text = TextAreaField(
        'Describe Your Trip',
        validators=[
            DataRequired(message='Please enter a description of your trip'),
            Length(min=20, max=5000, message='Description must be between 20 and 5000 characters')
        ],
        render_kw={
            'placeholder': 'Example: I\'m planning a business trip to New York from San Francisco next week. '
                          'Flying out Monday morning on United, staying at the Hilton Midtown for 3 nights. '
                          'I have meetings on Tuesday at 2pm and Wednesday at 10am. Flying back Thursday evening.',
            'rows': 8,
            'class': 'form-control'
        }
    )
    
    traveler_name = StringField(
        'Primary Traveler Name',
        validators=[Optional(), Length(max=100)],
        render_kw={
            'placeholder': 'John Doe (optional)',
            'class': 'form-control'
        }
    )
    
    trip_type = SelectField(
        'Trip Type',
        choices=[
            ('', 'Auto-detect'),
            ('BUSINESS', 'Business'),
            ('LEISURE', 'Leisure'),
            ('MIXED', 'Mixed')
        ],
        validators=[Optional()],
        render_kw={'class': 'form-select'}
    )
    
    auto_enhance = BooleanField(
        'Suggest enhancements and recommendations',
        default=True,
        render_kw={'class': 'form-check-input'}
    )


class ReviewParsedForm(FlaskForm):
    """Form for reviewing and editing parsed itinerary data"""
    parsed_data = HiddenField('Parsed Data', validators=[DataRequired()])
    title = StringField(
        'Title',
        validators=[DataRequired(), Length(max=255)],
        render_kw={'class': 'form-control'}
    )
    start_date = StringField(
        'Start Date',
        validators=[DataRequired()],
        render_kw={'class': 'form-control', 'type': 'date'}
    )
    end_date = StringField(
        'End Date',
        validators=[DataRequired()],
        render_kw={'class': 'form-control', 'type': 'date'}
    )
    status = SelectField(
        'Status',
        choices=[
            ('DRAFT', 'Draft'),
            ('PLANNED', 'Planned'),
            ('CONFIRMED', 'Confirmed')
        ],
        render_kw={'class': 'form-select'}
    )


@nlp_bp.route('/parse', methods=['GET', 'POST'])
def parse_itinerary():
    """Parse natural language into itinerary"""
    form = NLPParseForm()
    
    # Check if NLP parsing is enabled
    if not os.getenv('ENABLE_NLP_PARSING', 'true').lower() == 'true':
        flash('NLP parsing feature is currently disabled', 'warning')
        return redirect(url_for('itineraries.list'))
    
    # Check for OpenRouter API key
    if not os.getenv('OPENROUTER_API_KEY'):
        flash('OpenRouter API key not configured. Please set OPENROUTER_API_KEY in .env.local', 'error')
        return redirect(url_for('itineraries.list'))
    
    if form.validate_on_submit():
        try:
            # Initialize parser
            parser = ItineraryNLPParser(
                api_client=current_app.api_client
            )
            
            # Build context from form data
            context = {}
            if form.traveler_name.data:
                names = form.traveler_name.data.strip().split(' ', 1)
                context['primary_traveler'] = {
                    'first_name': names[0],
                    'last_name': names[1] if len(names) > 1 else 'Traveler'
                }
            
            if form.trip_type.data:
                context['trip_type'] = form.trip_type.data
            
            # Parse the text
            result = parser.parse(form.text.data, context)
            
            if result['success']:
                # Store parsed data in session for review
                parsed_data = result['data']
                
                # Get enhancements if requested
                if form.auto_enhance.data:
                    enhancement_result = parser.enhance_itinerary(parsed_data)
                    if enhancement_result['success']:
                        suggestions = enhancement_result.get('suggestions', {})
                    else:
                        suggestions = None
                else:
                    suggestions = None
                
                # Render review page
                return render_template(
                    'nlp/review.html',
                    parsed_data=parsed_data,
                    suggestions=suggestions,
                    original_text=form.text.data,
                    extracted_info=result.get('extracted_info', {}),
                    model_used=result.get('model_used'),
                    tokens_used=result.get('tokens_used')
                )
            else:
                flash(f"Failed to parse itinerary: {result.get('error', 'Unknown error')}", 'error')
                if 'validation_errors' in result:
                    for error in result['validation_errors']:
                        flash(f"Validation: {error}", 'warning')
        
        except Exception as e:
            logger.error(f"Error parsing itinerary: {e}")
            flash(f"An error occurred while parsing: {str(e)}", 'error')
    
    return render_template('nlp/parse.html', form=form)


@nlp_bp.route('/review', methods=['POST'])
def review_parsed():
    """Review and submit parsed itinerary"""
    try:
        # Get parsed data from form
        parsed_data = request.form.get('parsed_data')
        if not parsed_data:
            flash('No parsed data found', 'error')
            return redirect(url_for('nlp.parse_itinerary'))
        
        # Parse JSON data
        try:
            itinerary_data = json.loads(parsed_data)
        except json.JSONDecodeError:
            flash('Invalid parsed data format', 'error')
            return redirect(url_for('nlp.parse_itinerary'))
        
        # Apply any edits from the form
        if 'title' in request.form:
            itinerary_data['title'] = request.form['title']
        if 'start_date' in request.form:
            itinerary_data['start_date'] = request.form['start_date']
        if 'end_date' in request.form:
            itinerary_data['end_date'] = request.form['end_date']
        if 'status' in request.form:
            itinerary_data['status'] = request.form['status']
        
        # Create itinerary via API
        result = current_app.api_client.create_itinerary(itinerary_data)
        
        if result.get('success') or 'id' in result:
            itinerary_id = result.get('id') or result.get('data', {}).get('id')
            flash('Itinerary created successfully from natural language!', 'success')
            return redirect(url_for('itineraries.view', itinerary_id=itinerary_id))
        else:
            flash(f"Failed to create itinerary: {result.get('message', 'Unknown error')}", 'error')
            return redirect(url_for('nlp.parse_itinerary'))
            
    except APIValidationError as e:
        flash(f"Validation error: {str(e)}", 'error')
        for error in e.errors:
            flash(f"Field error: {error}", 'warning')
        return redirect(url_for('nlp.parse_itinerary'))
        
    except Exception as e:
        logger.error(f"Error creating itinerary from parsed data: {e}")
        flash(f"An error occurred: {str(e)}", 'error')
        return redirect(url_for('nlp.parse_itinerary'))


@nlp_bp.route('/api/parse', methods=['POST'])
def api_parse():
    """API endpoint for parsing text (AJAX)"""
    try:
        data = request.get_json()
        if not data or 'text' not in data:
            return jsonify({
                'success': False,
                'error': 'No text provided'
            }), 400
        
        # Initialize parser
        parser = ItineraryNLPParser(
            api_client=current_app.api_client
        )
        
        # Parse the text
        result = parser.parse(
            data['text'],
            data.get('context', {})
        )
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Error in API parse: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@nlp_bp.route('/api/enhance/<itinerary_id>', methods=['POST'])
def api_enhance(itinerary_id):
    """API endpoint for enhancing existing itinerary with AI"""
    try:
        # Get existing itinerary
        itinerary = current_app.api_client.get_itinerary(itinerary_id)
        
        if not itinerary.get('success', True):
            return jsonify({
                'success': False,
                'error': 'Itinerary not found'
            }), 404
        
        # Initialize parser
        parser = ItineraryNLPParser(
            api_client=current_app.api_client
        )
        
        # Get enhancements
        result = parser.enhance_itinerary(
            itinerary.get('data', itinerary)
        )
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Error enhancing itinerary: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@nlp_bp.route('/api/add-segments/<itinerary_id>', methods=['POST'])
def api_add_segments(itinerary_id):
    """API endpoint for adding segments via natural language"""
    try:
        data = request.get_json()
        if not data or 'text' not in data:
            return jsonify({
                'success': False,
                'error': 'No text provided'
            }), 400
        
        # Get existing itinerary
        itinerary = current_app.api_client.get_itinerary(itinerary_id)
        
        if not itinerary.get('success', True):
            return jsonify({
                'success': False,
                'error': 'Itinerary not found'
            }), 404
        
        # Initialize parser
        parser = ItineraryNLPParser(
            api_client=current_app.api_client
        )
        
        # Parse and add segments
        result = parser.parse_partial(
            data['text'],
            itinerary.get('data', itinerary)
        )
        
        if result['success']:
            # Update itinerary via API
            update_result = current_app.api_client.update_itinerary(
                itinerary_id,
                result['data']
            )
            
            if update_result.get('success', True):
                return jsonify({
                    'success': True,
                    'data': update_result.get('data', update_result)
                })
            else:
                return jsonify({
                    'success': False,
                    'error': 'Failed to update itinerary'
                }), 500
        else:
            return jsonify(result), 400
            
    except Exception as e:
        logger.error(f"Error adding segments: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@nlp_bp.route('/examples')
def examples():
    """Show example natural language inputs"""
    examples = [
        {
            'title': 'Business Trip',
            'text': "I'm planning a business trip to New York from San Francisco next Monday. "
                   "Flying out on United flight UA325 at 8am, returning Friday evening on UA890. "
                   "Staying at the Marriott Times Square. I have client meetings on Tuesday at 2pm "
                   "and Wednesday at 10am at their office on 5th Avenue."
        },
        {
            'title': 'Family Vacation',
            'text': "Family vacation to Hawaii from July 15-22. We're a family of 4 (2 adults, 2 kids). "
                   "Flying from LAX to Honolulu, staying at the Hilton Hawaiian Village. "
                   "Want to do a Pearl Harbor tour, snorkeling at Hanauma Bay, and a luau dinner show."
        },
        {
            'title': 'Weekend Getaway',
            'text': "Quick weekend trip to Las Vegas next month. Flying Southwest from Phoenix on "
                   "Friday afternoon, returning Sunday night. Staying at the Bellagio. "
                   "Have tickets for Cirque du Soleil on Saturday night."
        },
        {
            'title': 'International Business',
            'text': "Flying to London next week for a conference. Departing JFK on Monday evening, "
                   "British Airways flight BA112. Staying at the Hilton Park Lane for 4 nights. "
                   "Conference runs Tuesday through Thursday at ExCeL London. "
                   "Flying back Friday morning."
        },
        {
            'title': 'Multi-City Tour',
            'text': "European trip starting March 10. Flying into Paris, staying 3 nights at "
                   "Hotel Le Marais. Then train to Amsterdam for 2 nights at the Pulitzer. "
                   "Finally flying to Rome for 3 nights before returning home on March 20."
        }
    ]
    
    return render_template('nlp/examples.html', examples=examples)