from fastapi import APIRouter
from app.schemas.aadhaar import (
    AadhaarValidationRequest, GenerateAadhaarOTPRequest, VerifyAadhaarOTPRequest,
    AadhaarValidationResponse, GenerateAadhaarOTPResponse, VerifyAadhaarOTPResponse
)
from app.services.aadhaar_client import aadhaar_client
from app.core.response import success_response
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/aadhaar", tags=["Aadhaar"])

@router.post(
    "/validate",
    response_model=AadhaarValidationResponse,
    summary="Validate Aadhaar Number",
    description="Validate an Aadhaar number using the external KYC provider and return the verification details."
)
async def validate_aadhaar(request: AadhaarValidationRequest):
    logger.info(f"Incoming request: validate aadhaar for {request.aadhaar_number}")
    logger.info(f"Outgoing request: calling aadhaar_client.validate_aadhaar for {request.aadhaar_number}")
    
    response = await aadhaar_client.validate_aadhaar(request.aadhaar_number)
    
    logger.info(f"Success: Aadhaar validated for {request.aadhaar_number}")
    
    # Return the external API response unchanged (or using existing success_response)
    message = response.get("message", "Aadhaar validation successful") if isinstance(response, dict) else "Aadhaar validation successful"
    data = response.get("data", response) if isinstance(response, dict) else response
    
    return success_response(message=message, data=data)

@router.post(
    "/generate-otp",
    response_model=GenerateAadhaarOTPResponse,
    summary="Generate Aadhaar OTP",
    description="Generates an OTP on the Aadhaar-linked mobile number using the external Aadhaar KYC service."
)
async def generate_aadhaar_otp(request: GenerateAadhaarOTPRequest):
    logger.info(f"Incoming request: generate aadhaar otp for {request.id_number}")
    logger.info(f"Outgoing request: calling aadhaar_client.generate_aadhaar_otp for {request.id_number}")
    
    response = await aadhaar_client.generate_aadhaar_otp(request.id_number)
    
    logger.info(f"Success: Aadhaar OTP generated for {request.id_number}")
    
    message = response.get("message", "OTP sent successfully") if isinstance(response, dict) else "OTP sent successfully"
    data = response.get("data", response) if isinstance(response, dict) else response
    
    return success_response(message=message, data=data)

@router.post(
    "/verify-otp",
    response_model=VerifyAadhaarOTPResponse,
    summary="Verify Aadhaar OTP",
    description="Verifies the OTP sent to the Aadhaar-linked mobile number and completes Aadhaar verification."
)
async def verify_aadhaar_otp(request: VerifyAadhaarOTPRequest):
    logger.info(f"Incoming request: verify aadhaar otp for request_id {request.request_id}")
    logger.info(f"Outgoing request: calling aadhaar_client.verify_aadhaar_otp for {request.request_id}")
    
    response = await aadhaar_client.verify_aadhaar_otp(request.request_id, request.otp)
    
    logger.info(f"Success: Aadhaar OTP verified for request_id {request.request_id}")
    
    message = response.get("message", "Aadhaar verification successful") if isinstance(response, dict) else "Aadhaar verification successful"
    data = response.get("data", response) if isinstance(response, dict) else response
    
    return success_response(message=message, data=data)
