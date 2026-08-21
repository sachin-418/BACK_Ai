from sqlalchemy import create_engine, Column, String, DateTime, Float, Integer, Boolean, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.dialects.postgresql import UUID
import uuid
from datetime import datetime

Base = declarative_base()

class Session(Base):
    __tablename__ = "sessions"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    created_at = Column(DateTime, default=datetime.utcnow)
    session_type = Column(String)
    status = Column(String, default="in_progress")

class Symptom(Base):
    __tablename__ = "symptoms"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    session_id = Column(String, ForeignKey("sessions.id"))
    symptom_name = Column(String)
    is_present = Column(Boolean)
    confidence = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)

class Prediction(Base):
    __tablename__ = "predictions"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    session_id = Column(String, ForeignKey("sessions.id"))
    disease_name = Column(String)
    probability = Column(Float)
    confidence_category = Column(String)
    rank = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)
