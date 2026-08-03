from fastapi import APIRouter, UploadFile, File, Form, Path
from typing import Optional
from app.schemas.video_kyc import (
    VideoKycStep, VideoKycUploadResponse, 
    VideoKYCStatusResponse, VideoKYCSubmitResponse,
    KYCReportResponse, KYCAuditResponse, KYCEvidenceResponse
)
from app.services.video_kyc_service import (
    video_kyc_service, 
    ImageQualityValidationError, 
    FaceDetectionValidationError
)
from app.services.kyc_decision_service import kyc_decision_service
from app.services.audit_service import audit_service
from app.core.response import success_response, error_response
from fastapi import APIRouter, UploadFile, File, Form, Path, Depends, Header
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.repositories.user_repository import UserRepository
from app.services.verification_progress_service import verification_progress_service
import logging
import os
from app.services.video_kyc_service import UPLOAD_DIR, ALLOWED_EXTENSIONS, ALLOWED_VIDEO_EXTENSIONS

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/video-kyc", tags=["Video KYC"])

@router.post(
    "/upload",
    response_model=VideoKycUploadResponse,
    summary="Upload Video KYC Image",
    description="Uploads one image for a specific Video KYC step.",
    responses={
        400: {
            "description": "Validation failed",
            "content": {
                "application/json": {
                    "example": {
                        "success": False,
                        "message": "Image quality validation failed.",
                        "errors": ["Image is blurry", "Resolution too low"]
                    }
                }
            }
        }
    }
)
async def upload_video_kyc_image(
    step: VideoKycStep = Form(...),
    image: UploadFile = File(...),
    session_id: Optional[str] = Form(None),
    db: AsyncSession = Depends(get_db)
):
    logger.info(f"Incoming request: Video KYC upload for step: {step.value}")
    
    try:
        result = await video_kyc_service.process_upload(step.value, image, session_id, db=db)
        await db.commit()
    except ValueError as e:
        return error_response(message=str(e), status_code=400, error_code="VALIDATION_ERROR")
    except ImageQualityValidationError as e:
        return error_response(message=str(e), status_code=400, errors=e.errors)
    except FaceDetectionValidationError as e:
        return error_response(message=str(e), status_code=400)
    
    return success_response(message="Image uploaded successfully", data=result)

@router.get(
    "/status/{session_id}",
    response_model=VideoKYCStatusResponse,
    summary="Get Video KYC Status",
    description="Retrieve the current progress and pending steps of a Video KYC session."
)
async def get_video_kyc_status(session_id: str = Path(...), db: AsyncSession = Depends(get_db)):
    logger.info(f"Incoming request: Get Video KYC status for session_id {session_id}")
    
    try:
        status_data = await video_kyc_service.get_status(session_id, db=db)
        return status_data
    except ValueError as e:
        return error_response(message=str(e), status_code=404, error_code="SESSION_NOT_FOUND")

@router.post(
    "/submit/{session_id}",
    response_model=VideoKYCSubmitResponse,
    summary="Submit Video KYC",
    description="Validates that all required steps are completed for a session."
)
async def submit_video_kyc(
    session_id: str = Path(...), 
    db: AsyncSession = Depends(get_db),
    x_user_id: str = Header(None, alias="X-User-Id")
):
    logger.info(f"Incoming request: Submit Video KYC for session_id {session_id}")
    
    try:
        result = await video_kyc_service.submit_kyc(session_id, db=db)
        await db.commit()
    except ImageQualityValidationError as e:
        return error_response(message=str(e), status_code=400, errors=e.errors)
    except FaceDetectionValidationError as e:
        return error_response(message=str(e), status_code=400)
    except ValueError as e:
        return error_response(message=str(e), status_code=400)
        
    if not result["success"]:
        return error_response(
            message=result.get("message", "Video KYC is incomplete."),
            status_code=400,
            missing_steps=result.get("missing_steps"),
            details=result.get("details")
        )
        
    if x_user_id and x_user_id.isdigit() and result.get("final_status") == "PASS":
        user_id = int(x_user_id)
        user_repo = UserRepository(db)
        user = await user_repo.get_by_id(user_id)
        if user:
            user.video_kyc_verified = True
            await user_repo.update(user)
            await verification_progress_service.update_progress(user_id, db)
            await db.commit()
            
    return success_response(
        message=result["message"],
        data={"session_id": session_id},
        details=result.get("details"),
        final_status=result.get("final_status")
    )

@router.get(
    "/report/{session_id}",
    response_model=KYCReportResponse,
    summary="Get KYC Decision Report",
    description="Generates and returns the final KYC decision report based on aggregated verification results."
)
async def get_kyc_report(session_id: str = Path(...), db: AsyncSession = Depends(get_db)):
    logger.info(f"Incoming request: Get KYC Report for session_id {session_id}")
    
    try:
        report = await kyc_decision_service.generate_final_report(session_id, db=db)
        await db.commit()
        return report
    except ValueError as e:
        return error_response(message=str(e), status_code=404, error_code="SESSION_NOT_FOUND")

@router.get(
    "/audit/{session_id}",
    response_model=KYCAuditResponse,
    summary="Get KYC Audit Trail",
    description="Retrieves the entire chronological audit trail for the session."
)
async def get_kyc_audit(session_id: str = Path(...), db: AsyncSession = Depends(get_db)):
    logger.info(f"Incoming request: Get Audit Trail for session_id {session_id}")
    
    try:
        # Just to verify session exists
        await video_kyc_service.get_status(session_id, db=db)
    except ValueError as e:
        return error_response(message=str(e), status_code=404, error_code="SESSION_NOT_FOUND")
        
    trail = await audit_service.get_audit_trail(session_id, db=db)
    return trail

@router.get(
    "/evidence/{session_id}",
    response_model=KYCEvidenceResponse,
    summary="Get KYC Evidence",
    description="Returns paths/filenames of all collected evidences for the session."
)
async def get_kyc_evidence(session_id: str = Path(...), db: AsyncSession = Depends(get_db)):
    logger.info(f"Incoming request: Get Evidence for session_id {session_id}")
    
    try:
        await video_kyc_service.get_status(session_id, db=db)
    except ValueError as e:
        return error_response(message=str(e), status_code=404, error_code="SESSION_NOT_FOUND")
        
    session_dir = os.path.join(UPLOAD_DIR, session_id)
    
    def find_file(step_name, is_video=False):
        extensions = ALLOWED_VIDEO_EXTENSIONS if is_video else ALLOWED_EXTENSIONS
        for ext in extensions:
            if os.path.exists(os.path.join(session_dir, f"{step_name}{ext}")):
                return f"{step_name}{ext}"
        return None
        
    evidence = {
        "session_id": session_id,
        "images": {
            "face": find_file("face"),
            "face_with_aadhaar": find_file("face_with_aadhaar"),
            "face_with_pan": find_file("face_with_pan"),
            "aadhaar_front": find_file("aadhaar_front"),
            "aadhaar_back": find_file("aadhaar_back"),
            "pan_front": find_file("pan_front")
        },
        "video": find_file("liveness_video", is_video=True),
        "report": "kyc_report.json" if os.path.exists(os.path.join(session_dir, "kyc_report.json")) else None
    }
    
    return evidence
