"""
Routes for segment management
"""

import logging
from flask import Blueprint, render_template

logger = logging.getLogger(__name__)

segments_bp = Blueprint('segments', __name__)


@segments_bp.route('/')
def list():
    """List segments"""
    # TODO: Implement segment listing
    return "<h1>Segments</h1>"