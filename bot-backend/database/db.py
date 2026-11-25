import os
from pymongo import MongoClient
from dotenv import load_dotenv

# Load the environment variables from the Node.js backend directory
dotenv_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'backend', '.env')
load_dotenv(dotenv_path)

# Ensure fallback in case .env doesn't load
MONGODB_URI = os.environ.get('MONGODB_URI', 'mongodb://localhost:27017/weaving_mill_db')

# Singleton database connection
_client = None
_db = None

def get_db():
    global _client, _db
    if _client is None:
        _client = MongoClient(MONGODB_URI)
        # Extract the database name from the URI or default to weaving_mill_db
        db_name = MONGODB_URI.split('/')[-1].split('?')[0]
        if not db_name:
            db_name = 'weaving_mill_db'
        _db = _client[db_name]
    return _db
