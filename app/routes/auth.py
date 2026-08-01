from fastapi import APIRouter
from app.schemas.auth import SendOTPRequest, VerifyOTPRequest, SuccessResponseModel, ErrorResponseModel
from app.services.auth_client import auth_client
from app.core.response import success_response
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])

send_otp_responses = {
    200: {
        "description": "Success Response",
        "model": SuccessResponseModel,
        "content": {
            "application/json": {
                "example": {
                    "success": True,
                    "message": "OTP sent successfully",
                    "data": {
                        "mobileNumber": "9876543210"
                    }
                }
            }
        }
    },
    400: {
        "description": "External API Error",
        "model": ErrorResponseModel,
        "content": {
            "application/json": {
                "example": {
                    "success": False,
                    "message": "Invalid or expired OTP",
                    "error_code": "EXTERNAL_API_ERROR"
                }
            }
        }
    },
    422: {
        "description": "Validation Error",
        "model": ErrorResponseModel,
        "content": {
            "application/json": {
                "example": {
                    "success": False,
                    "message": "Validation Error",
                    "error_code": "VALIDATION_ERROR"
                }
            }
        }
    }
}

verify_otp_responses = {
    200: {
        "description": "Success Response",
        "model": SuccessResponseModel,
        "content": {
            "application/json": {
                "example": {
                    "success": True,
                    "message": "OTP verified successfully",
                    "data": {
                        "mobileNumber": "9876543210"
                    }
                }
            }
        }
    },
    400: {
        "description": "External API Error",
        "model": ErrorResponseModel,
        "content": {
            "application/json": {
                "example": {
                    "success": False,
                    "message": "Invalid or expired OTP",
                    "error_code": "EXTERNAL_API_ERROR"
                }
            }
        }
    },
    422: {
        "description": "Validation Error",
        "model": ErrorResponseModel,
        "content": {
            "application/json": {
                "example": {
                    "success": False,
                    "message": "Validation Error",
                    "error_code": "VALIDATION_ERROR"
                }
            }
        }
    }
}

@router.post(
    "/send-otp",
    summary="Send OTP to the user's registered mobile number.",
    description="Accepts a 10-digit mobile number and forwards the request to the external authentication service to send an OTP.",
    responses=send_otp_responses
)
async def send_otp(request: SendOTPRequest):
    logger.info(f"Incoming request: send-otp for mobile {request.mobileNumber}")
    logger.info(f"Outgoing request: calling auth_client.send_otp for {request.mobileNumber}")
    
    response = await auth_client.send_otp(request.mobileNumber)
    
    logger.info(f"Success: OTP sent to {request.mobileNumber}")
    message = response.get("message", "OTP sent successfully")
    data = response.get("data", response)
    
    return success_response(message=message, data=data)


@router.post(
    "/verify-otp",
    summary="Verify OTP.",
    description="Accepts a mobile number and a 6-digit OTP, forwards the request to the external authentication service, and returns the verification result.",
    responses=verify_otp_responses
)
async def verify_otp(request: VerifyOTPRequest):
    logger.info(f"Incoming request: verify-otp for mobile {request.mobileNumber}")
    logger.info(f"Outgoing request: calling auth_client.verify_otp for {request.mobileNumber}")
    
    response = await auth_client.verify_otp(request.mobileNumber, request.otp)
    
    logger.info(f"Success: OTP verified for {request.mobileNumber}")
    message = response.get("message", "OTP verified successfully")
    data = response.get("data", response)
    
    return success_response(message=message, data=data)
