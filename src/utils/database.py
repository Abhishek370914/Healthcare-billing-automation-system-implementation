from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config.config import settings

Base = declarative_base()
engine = create_engine(settings.database_url, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)

class Claim(Base):
    __tablename__ = "claims"
    
    id = Column(Integer, primary_key=True, index=True)
    claim_number = Column(String, unique=True, index=True)
    patient_name = Column(String)
    provider_name = Column(String)
    service_date = Column(DateTime)
    billed_amount = Column(Float)
    paid_amount = Column(Float)
    denial_reason = Column(String, nullable=True)
    status = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    extra_data = Column(JSON)

class EOB(Base):
    __tablename__ = "eobs"
    
    id = Column(Integer, primary_key=True, index=True)
    claim_id = Column(Integer)
    eob_number = Column(String, unique=True)
    document_path = Column(String)
    parsed_data = Column(JSON)
    extracted_text = Column(Text)
    processing_status = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

class DenialPattern(Base):
    __tablename__ = "denial_patterns"
    
    id = Column(Integer, primary_key=True, index=True)
    denial_code = Column(String)
    denial_reason = Column(String)
    frequency = Column(Integer, default=1)
    resolution_strategy = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

class UnderpaymentAlert(Base):
    __tablename__ = "underpayment_alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    claim_id = Column(Integer)
    expected_amount = Column(Float)
    paid_amount = Column(Float)
    difference = Column(Float)
    confidence_score = Column(Float)
    ai_reasoning = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
