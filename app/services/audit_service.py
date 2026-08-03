import os
import json
from datetime import datetime
import logging
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.audit_repository import AuditRepository

logger = logging.getLogger(__name__)
UPLOAD_DIR = "uploads/video_kyc"

class AuditService:
    def get_audit_file_path(self, session_id: str) -> str:
        return os.path.join(UPLOAD_DIR, session_id, "audit.json")

    def _read_audit_log(self, session_id: str) -> list:
        file_path = self.get_audit_file_path(session_id)
        if not os.path.exists(file_path):
            return []
        with open(file_path, "r") as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                return []

    def _write_audit_log(self, session_id: str, data: list):
        file_path = self.get_audit_file_path(session_id)
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        with open(file_path, "w") as f:
            json.dump(data, f, indent=4)

    async def log_event(self, session_id: str, event: str, status: str = "SUCCESS", details: Optional[dict] = None, db: AsyncSession = None):
        if details is None:
            details = {}
            
        audit_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "session_id": session_id,
            "event": event,
            "status": status,
            "details": details
        }
        
        logs = self._read_audit_log(session_id)
        logs.append(audit_entry)
        self._write_audit_log(session_id, logs)
        
        if db:
            repo = AuditRepository(db)
            await repo.add_log({
                "session_id": session_id,
                "event": event,
                "status": status,
                "details": details
            })
        
        logger.info(f"Audit Log: [Session: {session_id}] [Event: {event}] [Status: {status}]")

    async def get_audit_trail(self, session_id: str, db: AsyncSession = None) -> dict:
        if db:
            repo = AuditRepository(db)
            db_logs = await repo.get_logs_by_session(session_id)
            logs = [
                {
                    "timestamp": l.created_at.isoformat(),
                    "session_id": l.session_id,
                    "event": l.event,
                    "status": l.status,
                    "details": l.details
                } for l in db_logs
            ]
        else:
            logs = self._read_audit_log(session_id)
            
        return {
            "session_id": session_id,
            "events": logs
        }

audit_service = AuditService()
