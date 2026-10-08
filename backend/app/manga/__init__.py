from flask import Blueprint

manga_bp = Blueprint('manga', __name__)

from app.manga import routes
