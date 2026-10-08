from flask import Blueprint

follow_bp = Blueprint('follow', __name__)

from app.follow import routes
