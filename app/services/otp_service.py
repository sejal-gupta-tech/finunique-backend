import logging
import secrets
import bcrypt
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from fastapi import HTTPException
from app.models.otp import OTPRecord
from app.services.msg91_client import msg91_client
from app.config import settings

logger = logging.getLogger(__name__)

class OTPService:
    def _generate_otp(self) -> str:
        # Generate a secure 6-digit OTP
        return "".join(secrets.choice("0123456789") for _ in range(settings.OTP_LENGTH))
        
    def _hash_otp(self, otp: str) -> str:
        # bcrypt requires bytes
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(otp.encode('utf-8'), salt)
        return hashed.decode('utf-8')
        
    def _verify_hash(self, plain_otp: str, hashed_otp: str) -> bool:
        return bcrypt.checkpw(plain_otp.encode('utf-8'), hashed_otp.encode('utf-8'))

    async def generate_and_send_otp(self, mobile_number: str, template_id: str, db: AsyncSession) -> dict:
        now = datetime.utcnow()
        
        # Check if there's an existing record for rate-limiting
        stmt = select(OTPRecord).where(OTPRecord.mobile_number == mobile_number).order_by(OTPRecord.created_at.desc())
        result = await db.execute(stmt)
        existing_record = result.scalars().first()
        
        if existing_record and existing_record.resend_after > now and not existing_record.is_verified:
            logger.warning(f"OTP resend requested too early for {mobile_number}")
            raise HTTPException(status_code=429, detail="Please wait before requesting a new OTP")

        # Generate new OTP
        plain_otp = self._generate_otp()
        hashed_otp = self._hash_otp(plain_otp)
        
        # Create new record
        expires_at = now + timedelta(minutes=settings.OTP_EXPIRY_MINUTES)
        resend_after = now + timedelta(seconds=settings.OTP_RESEND_SECONDS)
        
        # We can either update the existing or create a new one. Let's create a new one for auditability
        new_record = OTPRecord(
            mobile_number=mobile_number,
            otp_hash=hashed_otp,
            expires_at=expires_at,
            resend_after=resend_after,
            attempts=0,
            is_verified=False,
            created_at=now,
            last_sent_at=now
        )
        db.add(new_record)
        await db.flush() # flush to get the ID if needed, but not strictly necessary
        
        # Dispatch via MSG91
        try:
            msg91_response = await msg91_client.send_otp(mobile_number, plain_otp, template_id)
            logger.info(f"MSG91 dispatched OTP for {mobile_number}")
            return {"mobileNumber": mobile_number, "provider_response": msg91_response}
        except Exception as e:
            logger.error(f"Failed to send OTP via MSG91: {e}")
            raise HTTPException(status_code=500, detail="Failed to dispatch OTP")

    async def verify_otp(self, mobile_number: str, otp: str, db: AsyncSession) -> dict:
        now = datetime.utcnow()
        
        stmt = select(OTPRecord).where(
            OTPRecord.mobile_number == mobile_number
        ).order_by(OTPRecord.created_at.desc())
        
        result = await db.execute(stmt)
        record = result.scalars().first()
        
        if not record:
            raise HTTPException(status_code=404, detail="No OTP requested for this mobile number")
            
        if record.is_verified:
            raise HTTPException(status_code=400, detail="OTP already verified")
            
        if record.attempts >= settings.MAX_OTP_ATTEMPTS:
            raise HTTPException(status_code=400, detail="Maximum OTP verification attempts exceeded")
            
        if record.expires_at < now:
            raise HTTPException(status_code=400, detail="OTP has expired")
            
        record.attempts += 1
        
        if not self._verify_hash(otp, record.otp_hash):
            record.failed_attempts += 1
            await db.flush()
            raise HTTPException(status_code=400, detail="Invalid OTP")
            
        # Success
        record.is_verified = True
        record.verified_at = now
        await db.flush()
        
        return {"mobileNumber": mobile_number, "verified": True}

otp_service = OTPService()
