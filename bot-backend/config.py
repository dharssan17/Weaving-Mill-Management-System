import os

class Config:
    # Flask configuration
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key'
    DEBUG = False
    API_PORT = int(os.getenv("PORT", "5000"))
    
    # Future Database Configuration
    # SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///weavebot.db'
    # SQLALCHEMY_TRACK_MODIFICATIONS = False
