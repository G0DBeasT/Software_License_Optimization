from sqlalchemy import create_engine, Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
import os
from dotenv import load_dotenv

load_dotenv()

Base = declarative_base()

class Software(Base):
    __tablename__ = 'software'
    
    app_id = Column(String(50), primary_key=True)
    name = Column(String(100), nullable=False)
    price = Column(Float, nullable=False)
    
    # Relationship to usage records
    usages = relationship("LicenseUsage", back_populates="software", cascade="all, delete-orphan")

class LicenseUsage(Base):
    __tablename__ = 'license_usage'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    app_id = Column(String(50), ForeignKey('software.app_id'), nullable=False)
    date = Column(String(20), nullable=False) # e.g. "2023-01"
    licenses_purchased = Column(Integer, nullable=False)
    licenses_used = Column(Integer, nullable=True) # Nullable for future predictions
    predicted_optimal_licenses = Column(Integer, nullable=True)
    unused_licenses = Column(Integer, nullable=True)
    wasted_cost_usd = Column(Float, nullable=True)
    month_index = Column(Integer, nullable=True)
    
    software = relationship("Software", back_populates="usages")

class UserLicense(Base):
    __tablename__ = 'user_license'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    employee_id = Column(String(50))
    full_name = Column(String(100))
    email = Column(String(100))
    department = Column(String(100))
    plant_location = Column(String(100))
    designation = Column(String(100))
    product_name = Column(String(100))
    license_type = Column(String(50))
    device_type = Column(String(50))
    license_activation_date = Column(String(20))
    license_deactivation_date = Column(String(20), nullable=True)
    last_login_date = Column(String(20))
    login_count_last_30_days = Column(Integer)
    avg_session_duration_min = Column(Float)
    license_status = Column(String(20))
    app_id = Column(String(50), ForeignKey('software.app_id'), nullable=True)

class InventoryItem(Base):
    __tablename__ = 'inventory_item'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    category = Column(String(100), nullable=False, index=True)
    product_name = Column(String(150), nullable=False)
    license_count = Column(Integer, nullable=False, default=0)

import os
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, 'data', 'license_data.db')

# Use environment variable if set (for production PostgreSQL/MySQL), else fallback to SQLite
DATABASE_URL = os.getenv("DATABASE_URL", f'sqlite:///{DB_PATH}')
engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(bind=engine)

def init_db():
    Base.metadata.create_all(engine)

def get_session():
    return SessionLocal()
