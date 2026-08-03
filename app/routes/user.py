from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.repositories.user_repository import UserRepository
from app.core.response import error_response
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/user", tags=["User"])

@router.get(
    "/verification-progress/{user_id}",
    summary="Get Verification Progress",
    description="Retrieve the unified verification progress for a user."
)
async def get_verification_progress(user_id: int, db: AsyncSession = Depends(get_db)):
    logger.info(f"Incoming request: Get verification progress for user {user_id}")
    
    repo = UserRepository(db)
    user = await repo.get_by_id(user_id)
    
    if not user:
        return error_response(message="User not found", status_code=404, error_code="USER_NOT_FOUND")
        
    return {
        "mobile_verified": user.mobile_verified,
        "aadhaar_verified": user.aadhaar_verified,
        "pan_verified": user.pan_verified,
        "video_kyc_verified": user.video_kyc_verified,
        "verification_percentage": user.verification_percentage,
        "verification_status": user.verification_status
    }
