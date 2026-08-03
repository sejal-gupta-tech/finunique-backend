from fastapi import APIRouter, Depends, HTTPException
from app.schemas.auth import SendOTPRequest, VerifyOTPRequest, SuccessResponseModel, ErrorResponseModel
from app.services.otp_service import otp_service
from app.config import settings
from app.core.response import success_response
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.repositories.user_repository import UserRepository
from app.services.verification_progress_service import verification_progress_service
import logging
from datetime import datetime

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
async def send_otp(request: SendOTPRequest, db: AsyncSession = Depends(get_db)):
    logger.info(f"Incoming request: send-otp for mobile {request.mobileNumber}")
    logger.info(f"Generating and sending native OTP for {request.mobileNumber}")
    
    response = await otp_service.generate_and_send_otp(
        mobile_number=request.mobileNumber,
        template_id=settings.MSG91_TEMPLATE_ID_N_REG,
        db=db
    )
    
    repo = UserRepository(db)
    user = await repo.get_by_mobile(request.mobileNumber)
    if not user:
        await repo.create(request.mobileNumber)
    else:
        user.otp_sent = True
        await repo.update(user)
    
    # Commit transaction
    await db.commit()
    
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
async def verify_otp(request: VerifyOTPRequest, db: AsyncSession = Depends(get_db)):
    logger.info(f"Incoming request: verify-otp for mobile {request.mobileNumber}")
    
    response = await otp_service.verify_otp(
        mobile_number=request.mobileNumber,
        otp=request.otp,
        db=db
    )
    
    repo = UserRepository(db)
    user = await repo.get_by_mobile(request.mobileNumber)
    if not user:
        user = await repo.create(request.mobileNumber)
        
    user.otp_verified = True
    user.otp_verified_at = datetime.utcnow()
    user.mobile_verified = True
    await repo.update(user)
    
    # Commit transaction
    await db.commit()
    
    # Update progress
    await verification_progress_service.update_progress(user.id, db)
    await db.commit()
    
    logger.info(f"Success: OTP verified for {request.mobileNumber}")
    message = response.get("message", "OTP verified successfully")
    data = response.get("data", response)
    
    return success_response(message=message, data=data)
