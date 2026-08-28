import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.environ.get('FLASK_SECRET_KEY') or 'dev_key_fallback'
    
    # Base directory
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    
    # Ensure instance directory exists
    INSTANCE_DIR = os.path.join(BASE_DIR, 'instance')
    os.makedirs(INSTANCE_DIR, exist_ok=True)
    
    # SQLAlchemy configuration
    db_path = os.path.join(INSTANCE_DIR, 'itservice.db').replace('\\', '/')
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URI') or f'sqlite:///{db_path}'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # AI Configuration
    LLM_PROVIDER = os.environ.get('LLM_PROVIDER', 'ollama')
    OLLAMA_MODEL = os.environ.get('OLLAMA_MODEL', 'llama3.1:8b')
    OLLAMA_BASE_URL = os.environ.get('OLLAMA_BASE_URL', 'http://localhost:11434')
    
    # Demo Mode (String to Bool)
    DEMO_MODE = os.environ.get('DEMO_MODE', 'true').lower() in ['true', '1', 't', 'yes']
    
    # RAG Configuration
    CHROMA_PERSIST_DIRECTORY = os.path.join(INSTANCE_DIR, 'chroma_db')
    os.makedirs(CHROMA_PERSIST_DIRECTORY, exist_ok=True)
