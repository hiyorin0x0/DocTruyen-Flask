from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from config import Config

db = SQLAlchemy()
migrate = Migrate()
jwt = JWTManager()
cors = CORS()

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    cors.init_app(app, resources={r"/api/*": {"origins": "*"}})

    from app.auth.routes import auth_bp
    from app.auth import oauth
    from app.follow.routes import follow_bp
    from app.history.routes import history_bp
    from app.profile.routes import profile_bp
    from app.manga import manga_bp

    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(follow_bp, url_prefix='/api/follow')
    app.register_blueprint(history_bp, url_prefix='/api/history')
    app.register_blueprint(profile_bp, url_prefix='/api/profile')
    app.register_blueprint(manga_bp, url_prefix='/api/manga')

    from app.features import features
    from app.models import RevokedToken
    app.register_blueprint(features, url_prefix='/api')
    from app.admin import admin
    app.register_blueprint(admin, url_prefix='/api/admin')
    from app.ai_recommend import ai_bp
    app.register_blueprint(ai_bp, url_prefix='/api/ai')

    @jwt.token_in_blocklist_loader
    def token_revoked(header, payload):
        return db.session.get(RevokedToken, payload['jti']) is not None

    @app.errorhandler(400)
    @app.errorhandler(401)
    @app.errorhandler(403)
    @app.errorhandler(413)
    @app.errorhandler(503)
    @app.errorhandler(502)
    @app.errorhandler(409)
    @app.errorhandler(404)
    def api_error(error):
        db.session.rollback()
        from flask import jsonify
        return jsonify(message=error.description), error.code

    from sqlalchemy.exc import IntegrityError
    @app.errorhandler(IntegrityError)
    def duplicate_data(error):
        db.session.rollback()
        from flask import jsonify
        return jsonify(message='Dữ liệu bị trùng hoặc liên kết không hợp lệ. Hãy tải lại và kiểm tra số chương.'),409

    from pathlib import Path
    from flask import send_from_directory, abort
    frontend = Path(__file__).resolve().parents[2] / 'angular-frontend' / 'dist' / 'angular-frontend' / 'browser'

    @app.get('/media/<path:name>')
    def library_media(name):
        return send_from_directory(Path(app.instance_path) / 'media', name)

    @app.route('/')
    @app.route('/<path:path>')
    def frontend_page(path=''):
        if path.startswith('api/') or not frontend.exists(): abort(404)
        if path and (frontend / path).is_file():
            return send_from_directory(frontend, path, max_age=0 if path in ('index.html', 'sw.js', 'manifest.webmanifest') else None)
        if path and '.' in path.rsplit('/',1)[-1]: abort(404)
        return send_from_directory(frontend, 'index.html', max_age=0)

    return app
