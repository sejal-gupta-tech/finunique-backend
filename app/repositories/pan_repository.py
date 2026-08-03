from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.models.pan import PanVerification

class PanRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_pan(self, pan_number: str) -> PanVerification:
        result = await self.db.execute(
            select(PanVerification).where(PanVerification.pan_number == pan_number)
        )
        return result.scalars().first()

    async def create(self, data: dict) -> PanVerification:
        pan_ver = PanVerification(**data)
        self.db.add(pan_ver)
        await self.db.flush()
        return pan_ver
