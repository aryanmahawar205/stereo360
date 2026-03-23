from sqlalchemy import create_engine, text
from config import Config

def test_connection():
    """Test if Supabase connection works"""
    print("🔌 Testing Supabase connection...")
    print(f"Connecting to: {Config.DATABASE_URL[:30]}...")
    
    try:
        engine = create_engine(
            Config.DATABASE_URL,
            connect_args={
                "options": "-c statement_timeout=300000",
                "sslmode": "require"
            }
        )
        
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1"))
            print("✅ Connected to Supabase successfully!")
            
            version = conn.execute(text('SELECT version()')).fetchone()[0]
            print(f"✅ PostgreSQL version: {version[:80]}...")
            return True
            
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        return False

if __name__ == "__main__":
    test_connection()