from fastapi import APIRouter
from app.schemas.aadhaar import (
    AadhaarValidationRequest, GenerateAadhaarOTPRequest, VerifyAadhaarOTPRequest,
    AadhaarValidationResponse, GenerateAadhaarOTPResponse, VerifyAadhaarOTPResponse
)
from app.services.aadhaar_client import aadhaar_client
from app.core.response import success_response
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.repositories.aadhaar_repository import AadhaarRepository
from app.repositories.user_repository import UserRepository
from app.services.verification_progress_service import verification_progress_service
from fastapi import Header
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/aadhaar", tags=["Aadhaar"])

@router.post(
    "/validate",
    response_model=AadhaarValidationResponse,
    summary="Validate Aadhaar Number",
    description="Validate an Aadhaar number using the external KYC provider and return the verification details."
)
async def validate_aadhaar(
    request: AadhaarValidationRequest, 
    db: AsyncSession = Depends(get_db),
    x_user_id: str = Header(None, alias="X-User-Id")
):
    logger.info(f"Incoming request: validate aadhaar for {request.aadhaar_number}")
    logger.info(f"Outgoing request: calling aadhaar_client.validate_aadhaar for {request.aadhaar_number}")
    
    response = await aadhaar_client.validate_aadhaar(request.aadhaar_number)
    
    logger.info(f"Success: Aadhaar validated for {request.aadhaar_number}")
    
    message = response.get("message", "Aadhaar validation successful") if isinstance(response, dict) else "Aadhaar validation successful"
    data = response.get("data", response) if isinstance(response, dict) else response
    
    # Store AadhaarVerification
    repo = AadhaarRepository(db)
    verification_data = {
        "aadhaar_number": request.aadhaar_number,
        "aadhaar_status": data.get("status") if isinstance(data, dict) else None,
        "gender": data.get("gender") if isinstance(data, dict) else None,
        "state": data.get("state") if isinstance(data, dict) else None,
        "age_range": data.get("age_range") if isinstance(data, dict) else None,
        "masked_mobile": data.get("masked_mobile") if isinstance(data, dict) else None,
        "raw_response": response
    }
    await repo.create_verification(verification_data)
    await db.commit()
    
    if x_user_id and x_user_id.isdigit():
        user_id = int(x_user_id)
        user_repo = UserRepository(db)
        user = await user_repo.get_by_id(user_id)
        if user:
            user.aadhaar_verified = True
            await user_repo.update(user)
            await verification_progress_service.update_progress(user_id, db)
            await db.commit()
    
    return success_response(message=message, data=data)

@router.post(
    "/generate-otp",
    response_model=GenerateAadhaarOTPResponse,
    summary="Generate Aadhaar OTP",
    description="Generates an OTP on the Aadhaar-linked mobile number using the external Aadhaar KYC service."
)
async def generate_aadhaar_otp(request: GenerateAadhaarOTPRequest, db: AsyncSession = Depends(get_db)):
    logger.info(f"Incoming request: generate aadhaar otp for {request.id_number}")
    logger.info(f"Outgoing request: calling aadhaar_client.generate_aadhaar_otp for {request.id_number}")
    
    response = await aadhaar_client.generate_aadhaar_otp(request.id_number)
    
    logger.info(f"Success: Aadhaar OTP generated for {request.id_number}")
    
    message = response.get("message", "OTP sent successfully") if isinstance(response, dict) else "OTP sent successfully"
    data = response.get("data", response) if isinstance(response, dict) else response
    
    request_id = data.get("request_id") if isinstance(data, dict) else None
    if request_id:
        repo = AadhaarRepository(db)
        await repo.create_otp(aadhaar_number=request.id_number, request_id=request_id)
        await db.commit()
    
    return success_response(message=message, data=data)

@router.post(
    "/verify-otp",
    response_model=VerifyAadhaarOTPResponse,
    summary="Verify Aadhaar OTP",
    description="Verifies the OTP sent to the Aadhaar-linked mobile number and completes Aadhaar verification."
)
async def verify_aadhaar_otp(request: VerifyAadhaarOTPRequest, db: AsyncSession = Depends(get_db)):
    logger.info(f"Incoming request: verify aadhaar otp for request_id {request.request_id}")
    logger.info(f"Outgoing request: calling aadhaar_client.verify_aadhaar_otp for {request.request_id}")
    
    response = await aadhaar_client.verify_aadhaar_otp(request.request_id, request.otp)
    
    logger.info(f"Success: Aadhaar OTP verified for request_id {request.request_id}")
    
    message = response.get("message", "Aadhaar verification successful") if isinstance(response, dict) else "Aadhaar verification successful"
    data = response.get("data", response) if isinstance(response, dict) else response
    
    repo = AadhaarRepository(db)
    otp_entry = await repo.get_otp(request.request_id)
    if otp_entry:
        otp_entry.otp_verified = True
        otp_entry.verified_at = datetime.utcnow()
        await repo.update_otp(otp_entry)
        await db.commit()
    
    return success_response(message=message, data=data)
