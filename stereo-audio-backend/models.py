from sqlalchemy import Column, Integer, String, DateTime, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
from config import Config

# Base class for all models
Base = declarative_base()

class Device(Base):
    """
    Represents a connected phone/device
    
    Stores device info and channel assignment
    """
    __tablename__ = 'devices'
    
    # Primary key
    id = Column(Integer, primary_key=True)
    
    # Device identification
    ip_address = Column(String(50), nullable=False, unique=True)
    device_name = Column(String(100), nullable=False)
    
    # Audio assignment
    channel = Column(String(10), nullable=False)  # "left" or "right"
    
    # Timestamps
    connected_at = Column(DateTime, default=datetime.utcnow)
    last_seen = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<Device(name='{self.device_name}', ip='{self.ip_address}', channel='{self.channel}')>"
    
    def to_dict(self):
        """Convert to dictionary for JSON responses"""
        return {
            'id': self.id,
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
    """
    Get database session
    
    Usage:
        db = get_db()
        devices = db.query(Device).all()
        db.close()
    """
    return SessionLocal()

def init_db():
    """
    Initialize database (create all tables)
    
    Called when migrations aren't set up yet
    """
    Base.metadata.create_all(bind=engine)
    print("✅ Database initialized!")