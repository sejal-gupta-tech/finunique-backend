import logging
from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.user_repository import UserRepository

logger = logging.getLogger(__name__)

class VerificationProgressService:
    @staticmethod
    async def update_progress(user_id: int, db: AsyncSession):
        repo = UserRepository(db)
        user = await repo.get_by_id(user_id)
        
        if not user:
            logger.warning(f"VerificationProgressService: User {user_id} not found.")
            return

        percentage = 0
        status = "Pending"
        
        # Calculate percentage based on rules
        if user.mobile_verified and user.aadhaar_verified and user.pan_verified and user.video_kyc_verified:
            percentage = 100
            status = "KYC Completed"
        elif user.mobile_verified and user.aadhaar_verified and user.pan_verified:
            percentage = 80
            status = "PAN Verified"
        elif user.mobile_verified and user.aadhaar_verified:
            percentage = 40
            status = "Aadhaar Verified"
        elif user.mobile_verified:
            percentage = 10
            status = "Mobile Verified"

        user.verification_percentage = percentage
        user.verification_status = status
        
        await repo.update(user)
        logger.info(f"Verification progress updated for user {user_id}: {percentage}% ({status})")

verification_progress_service = VerificationProgressService()
