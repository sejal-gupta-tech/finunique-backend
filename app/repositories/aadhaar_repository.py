from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.models.aadhaar import AadhaarVerification, AadhaarOTP

class AadhaarRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_verification(self, mobile_number: str) -> AadhaarVerification:
        result = await self.db.execute(
            select(AadhaarVerification).where(AadhaarVerification.mobile_number == mobile_number)
        )
        return result.scalars().first()

    async def create_verification(self, data: dict) -> AadhaarVerification:
        verification = AadhaarVerification(**data)
        self.db.add(verification)
        await self.db.flush()
        return verification
        
    async def get_otp(self, request_id: str) -> AadhaarOTP:
        result = await self.db.execute(
            select(AadhaarOTP).where(AadhaarOTP.request_id == request_id)
        )
        return result.scalars().first()

    async def create_otp(self, aadhaar_number: str, request_id: str) -> AadhaarOTP:
        otp_entry = AadhaarOTP(aadhaar_number=aadhaar_number, request_id=request_id, otp_generated=True)
        self.db.add(otp_entry)
        await self.db.flush()
        return otp_entry
        
    async def update_otp(self, otp_entry: AadhaarOTP) -> AadhaarOTP:
        self.db.add(otp_entry)
        await self.db.flush()
        return otp_entry
