from fastapi import APIRouter
from app.schemas.pan import PanVerificationRequest, PanVerificationResponse
from app.services.pan_client import pan_client
from app.core.response import success_response
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.repositories.pan_repository import PanRepository
from app.repositories.user_repository import UserRepository
from app.services.verification_progress_service import verification_progress_service
from fastapi import Header
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/pan", tags=["PAN"])

@router.post(
    "/verify",
    response_model=PanVerificationResponse,
    summary="Verify PAN Details",
    description="Fetch PAN full details using the external PAN verification provider."
)
async def verify_pan(
    request: PanVerificationRequest, 
    db: AsyncSession = Depends(get_db),
    x_user_id: str = Header(None, alias="X-User-Id")
):
    logger.info(f"Incoming request: verify PAN for {request.pan_number}")
    logger.info(f"Outgoing request: calling pan_client.verify_pan for {request.pan_number}")
    
    response = await pan_client.verify_pan(request.pan_number, request.consent)
    
    logger.info(f"Success: PAN verified for {request.pan_number}")
    
    message = response.get("message", "PAN Info") if isinstance(response, dict) else "PAN Info"
    data = response.get("data", response) if isinstance(response, dict) else response
    
    # Store PanVerification
    repo = PanRepository(db)
    verification_data = {
        "pan_number": request.pan_number,
        "name": data.get("name") if isinstance(data, dict) else None,
        "dob": data.get("dob") if isinstance(data, dict) else None,
        "gender": data.get("gender") if isinstance(data, dict) else None,
        "phone": data.get("phone") if isinstance(data, dict) else None,
        "email": data.get("email") if isinstance(data, dict) else None,
        "address": data.get("address") if isinstance(data, dict) else None,
        "category": data.get("category") if isinstance(data, dict) else None,
        "verification_status": data.get("status") if isinstance(data, dict) else None,
        "request_uid": data.get("request_uid") if isinstance(data, dict) else None,
        "raw_response": response
    }
    await repo.create(verification_data)
    await db.commit()
    
    if x_user_id and x_user_id.isdigit():
        user_id = int(x_user_id)
        user_repo = UserRepository(db)
        user = await user_repo.get_by_id(user_id)
        if user:
            user.pan_verified = True
            await user_repo.update(user)
            await verification_progress_service.update_progress(user_id, db)
            await db.commit()
    
    return success_response(message=message, data=data)
