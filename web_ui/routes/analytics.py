"""
Routes for analytics dashboard
"""

import logging
from flask import Blueprint, render_template, current_app

logger = logging.getLogger(__name__)

analytics_bp = Blueprint('analytics', __name__)


@analytics_bp.route('/')
def overview():
    """Analytics overview"""
    # TODO: Implement analytics overview
    return render_template('analytics/overview.html', analytics={})