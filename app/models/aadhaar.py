from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.dialects.postgresql import JSONB
from datetime import datetime
from app.db.base import Base

class AadhaarVerification(Base):
    __tablename__ = "aadhaar_verifications"

    id = Column(Integer, primary_key=True, index=True)
    mobile_number = Column(String(15), index=True, nullable=True)
    aadhaar_number = Column(String(12), index=True, nullable=True)
    aadhaar_status = Column(String(50), nullable=True)
    masked_mobile = Column(String(20), nullable=True)
    gender = Column(String(10), nullable=True)
    state = Column(String(100), nullable=True)
    age_range = Column(String(20), nullable=True)
    request_id = Column(String(100), nullable=True)
    verified_at = Column(DateTime, default=datetime.utcnow)
    raw_response = Column(JSONB, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class AadhaarOTP(Base):
    __tablename__ = "aadhaar_otps"

    id = Column(Integer, primary_key=True, index=True)
    aadhaar_number = Column(String(12), index=True, nullable=False)
    request_id = Column(String(100), nullable=False)
    otp_generated = Column(Boolean, default=False)
    otp_verified = Column(Boolean, default=False)
    verified_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
