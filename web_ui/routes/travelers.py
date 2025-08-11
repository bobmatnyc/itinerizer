"""
Routes for traveler management
"""

import logging
from flask import Blueprint, render_template

logger = logging.getLogger(__name__)

travelers_bp = Blueprint('travelers', __name__)


@travelers_bp.route('/')
def list():
    """List travelers"""
    # TODO: Implement traveler listing
    return "<h1>Travelers</h1>"