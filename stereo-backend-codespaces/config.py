import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Configuration for the application"""
    
    # Database
    DATABASE_URL = os.getenv('DATABASE_URL')
    
    if not DATABASE_URL:
        raise ValueError("❌ DATABASE_URL not set! Create a .env file with your Supabase connection string.")
    
    # Server
    HTTP_PORT = 8080
    MQTT_PORT = 1883
    
    # Audio
    AUDIO_INPUT_DIR = "audio_input"
    AUDIO_OUTPUT_DIR = "audio_output"
    
    # Session
    SESSION_SECRET = "your-secret-key-here"