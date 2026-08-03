from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.models.audit import AuditLog

class AuditRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def add_log(self, data: dict) -> AuditLog:
        log = AuditLog(**data)
        self.db.add(log)
        await self.db.flush()
        return log
        
    async def get_logs_by_session(self, session_id: str) -> list[AuditLog]:
        result = await self.db.execute(
            select(AuditLog).where(AuditLog.session_id == session_id).order_by(AuditLog.created_at)
        )
        return result.scalars().all()
