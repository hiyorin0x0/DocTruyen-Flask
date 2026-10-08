import os
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()

class Config:
    MAX_CONTENT_LENGTH = 128 * 1024 * 1024
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key')
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', 'sqlite:///app.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY', 'jwt-dev-secret-key')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(days=7)

    OAUTH_ENABLED = os.environ.get('OAUTH_ENABLED', 'false').lower() == 'true'
    PASSWORD_RESET_ENABLED = os.environ.get('PASSWORD_RESET_ENABLED', 'false').lower() == 'true'
    SMTP_HOST = os.environ.get('SMTP_HOST', '')
    SMTP_PORT = int(os.environ.get('SMTP_PORT', '587'))
    SMTP_USER = os.environ.get('SMTP_USER', '')
    SMTP_PASSWORD = os.environ.get('SMTP_PASSWORD', '')
    SMTP_FROM = os.environ.get('SMTP_FROM', 'noreply@raiku.local')
    SMTP_SSL = os.environ.get('SMTP_SSL', 'false').lower() == 'true'
    SMTP_TLS = os.environ.get('SMTP_TLS', 'true').lower() == 'true'
    FRONTEND_URL = os.environ.get('FRONTEND_URL', 'http://127.0.0.1:5000')

    GOOGLE_CLIENT_ID = os.environ.get('GOOGLE_CLIENT_ID', '')
    GOOGLE_CLIENT_SECRET = os.environ.get('GOOGLE_CLIENT_SECRET', '')
    TWITTER_CLIENT_ID = os.environ.get('TWITTER_CLIENT_ID', '')
    TWITTER_CLIENT_SECRET = os.environ.get('TWITTER_CLIENT_SECRET', '')
    OAUTH_BASE_URL = os.environ.get('OAUTH_BASE_URL', 'http://127.0.0.1:5000')
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    SESSION_COOKIE_SECURE = os.environ.get('COOKIE_SECURE', 'false').lower() == 'true'
