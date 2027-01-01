import os
from dotenv import load_dotenv
load_dotenv()

from flask import Flask
from flask_cors import CORS
from config import Config

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # Enable CORS for the React frontend securely
    CORS(app, resources={
        r"/*": {
            "origins": os.getenv("FRONTEND_URL", "http://localhost:3000"),
            "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
            "allow_headers": ["Content-Type", "Authorization"]
        }
    })

    # Register Blueprints
    from routes.chatbot import bp as chatbot_bp
    app.register_blueprint(chatbot_bp, url_prefix='/api/bot')

    @app.route('/health')
    def health_check():
        return {"status": "ok", "service": "WeaveBot API"}

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(host=os.getenv("HOST", "127.0.0.1"), port=5001)
