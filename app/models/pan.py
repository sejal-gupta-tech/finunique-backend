from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.dialects.postgresql import JSONB
from datetime import datetime
from app.db.base import Base

class PanVerification(Base):
    __tablename__ = "pan_verifications"

    id = Column(Integer, primary_key=True, index=True)
    pan_number = Column(String(10), index=True, nullable=False)
    name = Column(String(200), nullable=True)
    dob = Column(String(20), nullable=True)
    gender = Column(String(10), nullable=True)
    phone = Column(String(20), nullable=True)
    email = Column(String(100), nullable=True)
    address = Column(JSONB, nullable=True)
    category = Column(String(50), nullable=True)
    verification_status = Column(String(50), nullable=True)
    request_uid = Column(String(100), nullable=True)
    raw_response = Column(JSONB, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
