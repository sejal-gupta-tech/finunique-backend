from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.models.user import UserVerification

class UserRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_mobile(self, mobile_number: str) -> UserVerification:
        result = await self.db.execute(
            select(UserVerification).where(UserVerification.mobile_number == mobile_number)
        )
        return result.scalars().first()

    async def get_by_id(self, user_id: int) -> UserVerification:
        result = await self.db.execute(
            select(UserVerification).where(UserVerification.id == user_id)
        )
        return result.scalars().first()

    async def create(self, mobile_number: str) -> UserVerification:
        user_ver = UserVerification(mobile_number=mobile_number, otp_sent=True)
        self.db.add(user_ver)
        await self.db.flush()
        return user_ver

    async def update(self, user_ver: UserVerification) -> UserVerification:
        self.db.add(user_ver)
        await self.db.flush()
        return user_ver
