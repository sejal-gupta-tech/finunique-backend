from enum import Enum
from pydantic import BaseModel
from typing import Optional, List

class VideoKycStep(str, Enum):
    face = "face"
    face_with_aadhaar = "face_with_aadhaar"
    face_with_pan = "face_with_pan"
    aadhaar_front = "aadhaar_front"
    aadhaar_back = "aadhaar_back"
    pan_front = "pan_front"
    liveness_video = "liveness_video"

class VideoKycUploadData(BaseModel):
    session_id: str
    step: str
    file_name: str

class VideoKycUploadResponse(BaseModel):
    success: bool
    message: str
    data: Optional[VideoKycUploadData] = None

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "success": True,
                    "message": "Image uploaded successfully",
                    "data": {
                        "session_id": "550e8400-e29b-41d4-a716-446655440000",
                        "step": "face",
                        "file_name": "face.jpg"
                    }
                }
            ]
        }
    }

class VideoKYCStatusResponse(BaseModel):
    session_id: str
    current_step: Optional[str] = None
    completed_steps: List[str]
    pending_steps: List[str]
    progress_percentage: int
    is_completed: bool

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "session_id": "550e8400-e29b-41d4-a716-446655440000",
                    "current_step": "aadhaar_front",
                    "completed_steps": [
                        "face",
                        "face_with_aadhaar",
                        "face_with_pan"
                    ],
                    "pending_steps": [
                        "aadhaar_front",
                        "aadhaar_back",
                        "pan_front"
                    ],
                    "progress_percentage": 50,
                    "is_completed": False
                }
            ]
        }
    }

class VideoKYCSubmitResponseData(BaseModel):
    session_id: str

class LivenessDetails(BaseModel):
    score: float
    passed: bool
    blink_detected: bool
    head_left: bool
    head_right: bool
    face_present: bool

class VideoKYCSubmitResponseDetails(BaseModel):
    face_to_aadhaar_similarity: float
    face_to_pan_similarity: float
    required_threshold: float
    liveness: Optional[LivenessDetails] = None

class VideoKYCSubmitResponse(BaseModel):
    success: bool
    message: str
    final_status: Optional[str] = None
    data: Optional[VideoKYCSubmitResponseData] = None
    details: Optional[VideoKYCSubmitResponseDetails] = None

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "success": True,
                    "message": "Face verification successful.",
                    "data": {
                        "session_id": "550e8400-e29b-41d4-a716-446655440000"
                    },
                    "details": {
                        "face_to_aadhaar_similarity": 84.5,
                        "face_to_pan_similarity": 81.2,
                        "required_threshold": 60,
                        "liveness": {
                            "score": 0.91,
                            "passed": True,
                            "blink_detected": True,
                            "head_left": True,
                            "head_right": True,
                            "face_present": True
                        }
                    }
                }
            ]
        }
    }

class KYCReportFaceMatching(BaseModel):
    aadhaar_similarity: float
    pan_similarity: float

class KYCReportLiveness(BaseModel):
    score: float
    status: str

class KYCReportDocument(BaseModel):
    status: str

class KYCReportChecks(BaseModel):
    image_quality: str
    face_detection: str
    ocr: str
    face_matching: KYCReportFaceMatching
    liveness: KYCReportLiveness

class KYCReportResponse(BaseModel):
    session_id: str
    status: str
    verification_time: str
    checks: KYCReportChecks

class KYCAuditEvent(BaseModel):
    timestamp: str
    session_id: str
    event: str
    status: str
    details: dict

class KYCAuditResponse(BaseModel):
    session_id: str
    events: list[KYCAuditEvent]

class KYCEvidenceImages(BaseModel):
    face: Optional[str] = None
    face_with_aadhaar: Optional[str] = None
    face_with_pan: Optional[str] = None
    aadhaar_front: Optional[str] = None
    aadhaar_back: Optional[str] = None
    pan_front: Optional[str] = None

class KYCEvidenceResponse(BaseModel):
    session_id: str
    images: KYCEvidenceImages
    video: Optional[str] = None
    report: Optional[str] = None
