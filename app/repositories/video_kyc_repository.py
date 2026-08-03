from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.models.video_kyc import (
    VideoKYCSession, VideoKYCImage, OCRResult,
    FaceMatchResult, LivenessResult, KYCReport
)

class VideoKycRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_session(self, session_id: str) -> VideoKYCSession:
        result = await self.db.execute(
            select(VideoKYCSession).where(VideoKYCSession.session_id == session_id)
        )
        return result.scalars().first()

    async def create_session(self, session_id: str) -> VideoKYCSession:
        session = VideoKYCSession(session_id=session_id)
        self.db.add(session)
        await self.db.flush()
        return session

    async def update_session(self, session: VideoKYCSession) -> VideoKYCSession:
        self.db.add(session)
        await self.db.flush()
        return session
        
    async def add_image(self, data: dict) -> VideoKYCImage:
        image = VideoKYCImage(**data)
        self.db.add(image)
        await self.db.flush()
        return image
        
    async def add_ocr_result(self, data: dict) -> OCRResult:
        ocr = OCRResult(**data)
        self.db.add(ocr)
        await self.db.flush()
        return ocr
        
    async def add_face_match(self, data: dict) -> FaceMatchResult:
        match = FaceMatchResult(**data)
        self.db.add(match)
        await self.db.flush()
        return match
        
    async def get_face_match(self, session_id: str) -> FaceMatchResult:
        result = await self.db.execute(
            select(FaceMatchResult).where(FaceMatchResult.session_id == session_id)
        )
        return result.scalars().first()

    async def add_liveness(self, data: dict) -> LivenessResult:
        liveness = LivenessResult(**data)
        self.db.add(liveness)
        await self.db.flush()
        return liveness
        
    async def get_liveness(self, session_id: str) -> LivenessResult:
        result = await self.db.execute(
            select(LivenessResult).where(LivenessResult.session_id == session_id)
        )
        return result.scalars().first()

    async def add_kyc_report(self, data: dict) -> KYCReport:
        report = KYCReport(**data)
        self.db.add(report)
        await self.db.flush()
        return report

    async def get_ocr_result(self, session_id: str, document_type: str) -> OCRResult:
        result = await self.db.execute(
            select(OCRResult).where(OCRResult.session_id == session_id, OCRResult.document_type == document_type)
        )
        return result.scalars().first()
