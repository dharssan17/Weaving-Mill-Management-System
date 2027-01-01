import os
from pymongo import MongoClient
from dotenv import load_dotenv

# Load the environment variables from the Node.js backend directory
dotenv_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'backend', '.env')
load_dotenv(dotenv_path)

# Ensure fallback in case .env doesn't load
MONGODB_URI = os.environ.get('MONGODB_URI', 'mongodb://127.0.0.1:27017/weaving_mill_db')

# Singleton database connection
_client = None
_db = None

def get_db():
    global _client, _db
    if _client is None:
        _client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=5000)
        _db = _client.get_default_database(default='weaving_mill_db')
    return _db
