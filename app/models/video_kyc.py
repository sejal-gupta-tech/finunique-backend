from sqlalchemy import Column, Integer, String, Boolean, DateTime, Float
from sqlalchemy.dialects.postgresql import JSONB
from datetime import datetime
from app.db.base import Base

class VideoKYCSession(Base):
    __tablename__ = "video_kyc_sessions"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(50), unique=True, index=True, nullable=False)
    user_id = Column(Integer, nullable=True)
    status = Column(String(50), default="IN_PROGRESS")
    current_step = Column(String(50), nullable=True)
    progress = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class VideoKYCImage(Base):
    __tablename__ = "video_kyc_images"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(50), index=True, nullable=False)
    step = Column(String(50), nullable=False)
    image_path = Column(String(255), nullable=False)
    crop_path = Column(String(255), nullable=True)
    uploaded_at = Column(DateTime, default=datetime.utcnow)

class OCRResult(Base):
    __tablename__ = "ocr_results"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(50), index=True, nullable=False)
    document_type = Column(String(50), nullable=False)
    name = Column(String(200), nullable=True)
    document_number = Column(String(50), nullable=True)
    dob = Column(String(20), nullable=True)
    gender = Column(String(20), nullable=True)
    raw_text = Column(String, nullable=True)
    raw_json = Column(JSONB, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class FaceMatchResult(Base):
    __tablename__ = "face_match_results"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(50), index=True, nullable=False)
    aadhaar_similarity = Column(Float, nullable=True)
    pan_similarity = Column(Float, nullable=True)
    overall_similarity = Column(Float, nullable=True)
    threshold = Column(Float, nullable=True)
    status = Column(String(50), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class LivenessResult(Base):
    __tablename__ = "liveness_results"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(50), index=True, nullable=False)
    blink_detected = Column(Boolean, default=False)
    head_left = Column(Boolean, default=False)
    head_right = Column(Boolean, default=False)
    face_present = Column(Boolean, default=False)
    liveness_score = Column(Float, nullable=True)
    status = Column(String(50), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class KYCReport(Base):
    __tablename__ = "kyc_reports"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(50), index=True, nullable=False)
    status = Column(String(50), nullable=False)
    report_json = Column(JSONB, nullable=True)
    verification_time = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
