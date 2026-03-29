from sqlalchemy import Column, Integer, String, DateTime, create_engine, inspect, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
from config import Config

# Base class for all models
Base = declarative_base()

class Device(Base):
    """
    Represents a connected phone/device
    """
    __tablename__ = 'devices'
    
    id = Column(Integer, primary_key=True)
    device_id = Column(String(100), nullable=False, unique=True)
    ip_address = Column(String(50), nullable=False)
    device_name = Column(String(100), nullable=False)
    channel = Column(String(10), nullable=False)  # "left" or "right"
    connected_at = Column(DateTime, default=datetime.utcnow)
    last_seen = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<Device(name='{self.device_name}', ip='{self.ip_address}', channel='{self.channel}')>"
    
    def to_dict(self):
        """Convert to dictionary for JSON responses"""
        return {
            'id': self.id,
            'device_id': self.device_id,
            'ip_address': self.ip_address,
            'device_name': self.device_name,
            'channel': self.channel,
            'connected_at': self.connected_at.isoformat(),
            'last_seen': self.last_seen.isoformat()
        }

# Database connection
engine = create_engine(Config.DATABASE_URL, echo=False)
SessionLocal = sessionmaker(bind=engine)

def get_db():
    """Get database session"""
    return SessionLocal()

def init_db():
    """Initialize database (create all tables)"""
    Base.metadata.create_all(bind=engine)

    # Backfill device_id on existing installations where schema predates device_id column
    inspector = inspect(engine)
    if 'devices' in inspector.get_table_names():
        columns = [c['name'] for c in inspector.get_columns('devices')]

        # Remove old unique constraint on ip_address (not required anymore)
        with engine.begin() as conn:
            try:
                conn.execute(text('ALTER TABLE devices DROP CONSTRAINT IF EXISTS devices_ip_address_key'))
                conn.execute(text('DROP INDEX IF EXISTS ix_devices_ip_address'))
            except Exception as e:
                print('⚠️ Could not drop ip_address unique constraint/index:', e)

        if 'device_id' not in columns:
            print('ℹ️ Adding device_id to existing devices table...')
            with engine.begin() as conn:
                try:
                    conn.execute(text('ALTER TABLE devices ADD COLUMN device_id VARCHAR(100)'))
                    conn.execute(text("UPDATE devices SET device_id = ip_address"))
                    conn.execute(text('ALTER TABLE devices ALTER COLUMN device_id SET NOT NULL'))
                    conn.execute(text('CREATE UNIQUE INDEX IF NOT EXISTS ix_devices_device_id ON devices(device_id)'))
                    print('✅ device_id column added and populated.')
                except Exception as e:
                    print('⚠️ Could not apply device_id migration:', e)

    print('✅ Database initialized!')