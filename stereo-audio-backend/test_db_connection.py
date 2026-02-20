from sqlalchemy import create_engine, text
from config import Config

def test_connection():
    """Test if Supabase connection works"""
    print("🔌 Testing Supabase connection...")
    print(f"Connecting to: {Config.DATABASE_URL[:30]}...")
    
    try:
        # Create engine with IPv4 preference
        engine = create_engine(
            Config.DATABASE_URL,
            connect_args={
                "options": "-c statement_timeout=300000",
                # This can help with IPv6 issues
                "sslmode": "require"
            }
        )
        
        # Try a simple query
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1"))
            print("✅ Connected to Supabase successfully!")
            
            # Get PostgreSQL version
            version = conn.execute(text('SELECT version()')).fetchone()[0]
            print(f"✅ PostgreSQL version: {version[:80]}...")
            return True
            
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        print("\n🔧 Troubleshooting:")
        print("   1. Try using Supabase connection pooler (port 6543)")
        print("   2. Check if your network supports IPv6")
        print("   3. Verify project is active in Supabase dashboard")
        print("   4. Try: DATABASE_URL=postgresql://...pooler.supabase.com:6543/...")
        return False

if __name__ == "__main__":
    test_connection()