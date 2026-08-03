from fastapi import APIRouter
from app.schemas.pan import PanVerificationRequest, PanVerificationResponse
from app.services.pan_client import pan_client
from app.core.response import success_response
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/pan", tags=["PAN"])

@router.post(
    "/verify",
    response_model=PanVerificationResponse,
    summary="Verify PAN Details",
    description="Fetch PAN full details using the external PAN verification provider."
)
async def verify_pan(request: PanVerificationRequest):
    logger.info(f"Incoming request: verify PAN for {request.pan_number}")
    logger.info(f"Outgoing request: calling pan_client.verify_pan for {request.pan_number}")
    
    response = await pan_client.verify_pan(request.pan_number, request.consent)
    
    logger.info(f"Success: PAN verified for {request.pan_number}")
    
    message = response.get("message", "PAN Info") if isinstance(response, dict) else "PAN Info"
    data = response.get("data", response) if isinstance(response, dict) else response
    
    return success_response(message=message, data=data)
