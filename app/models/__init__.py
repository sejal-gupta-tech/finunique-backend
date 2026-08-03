from app.db.base import Base
from app.models.user import UserVerification
from app.models.aadhaar import AadhaarVerification, AadhaarOTP
from app.models.pan import PanVerification
from app.models.video_kyc import (
    VideoKYCSession, VideoKYCImage, OCRResult, 
    FaceMatchResult, LivenessResult, KYCReport
)
from app.models.audit import AuditLog

from app.models.otp import OTPRecord
