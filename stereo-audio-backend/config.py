import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Configuration for the application"""
    
    # Get the base Supabase URL
    DATABASE_URL = os.getenv('DATABASE_URL')
    
    if not DATABASE_URL:
        raise ValueError("❌ DATABASE_URL not set!")
    
    # Force IPv4 by adding connection parameters
    # This tells psycopg2 to prefer IPv4
    if 'supabase.co' in DATABASE_URL and '?' not in DATABASE_URL:
        DATABASE_URL = DATABASE_URL + '?options=-c%%20statement_timeout=300000'
    
    # Server
    HTTP_PORT = 8080
    MQTT_PORT = 1883
    
    # Audio
    AUDIO_INPUT_DIR = "audio_input"
    AUDIO_OUTPUT_DIR = "audio_output"