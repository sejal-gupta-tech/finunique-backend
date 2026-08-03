import os
import json
from datetime import datetime
import logging
from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.video_kyc_repository import VideoKycRepository
from app.services.video_kyc_service import video_kyc_service, UPLOAD_DIR
from app.services.audit_service import audit_service
from app.core import config

import time

logger = logging.getLogger(__name__)

class KYCDecisionService:
    async def generate_final_report(self, session_id: str, db: AsyncSession = None) -> dict:
        logger.info(f"Generating Final KYC Decision Report for session {session_id}")
        await audit_service.log_event(session_id, "KYC Decision Started", db=db)
        start_time = time.time()
        
        session_data = video_kyc_service._read_session(session_id)
        if not session_data:
            raise ValueError(f"Session {session_id} not found")

        # Extract values
        face_match = session_data.get("face_match", {})
        liveness = session_data.get("liveness", {})
        ocr_completed = session_data.get("ocr_completed", False)
        
        aadhaar_sim = face_match.get("aadhaar_similarity", 0.0)
        pan_sim = face_match.get("pan_similarity", 0.0)
        req_threshold = config.FACE_MATCH_THRESHOLD * 100

        image_quality_pass = True
        face_detect_pass = True
        
        face_match_pass = aadhaar_sim >= req_threshold and pan_sim >= req_threshold
        liveness_pass = liveness.get("passed", False)
        ocr_pass = ocr_completed
        
        overall_pass = all([
            image_quality_pass, 
            face_detect_pass, 
            face_match_pass, 
            liveness_pass, 
            ocr_pass
        ])
        
        final_status = "PASS" if overall_pass else "FAIL"
        
        # Build reason if failed
        reason = "All checks passed."
        failed_reasons = []
        if not overall_pass:
            if not face_match_pass: failed_reasons.append("Face Matching")
            if not liveness_pass: failed_reasons.append("Liveness Detection")
            if not ocr_pass: failed_reasons.append("OCR Extraction")
            reason = f"Checks failed: {', '.join(failed_reasons)}"
        
        checks = {
            "image_quality": "PASS" if image_quality_pass else "FAIL",
            "face_detection": "PASS" if face_detect_pass else "FAIL",
            "ocr": "PASS" if ocr_pass else "FAIL",
            "face_matching": {
                "aadhaar_similarity": aadhaar_sim,
                "pan_similarity": pan_sim
            },
            "liveness": {
                "score": liveness.get("score", 0.0),
                "status": "PASS" if liveness_pass else "FAIL"
            }
        }
        
        report = {
            "session_id": session_id,
            "status": final_status,
            "verification_time": datetime.utcnow().isoformat(),
            "checks": checks
        }
        
        session_dir = os.path.join(UPLOAD_DIR, session_id)
        report_path = os.path.join(session_dir, "kyc_report.json")
        with open(report_path, "w") as f:
            json.dump(report, f, indent=4)
            
        # Update session.json
        session_data["status"] = "VERIFIED" if final_status == "PASS" else "FAILED"
        session_data["verification_time"] = report["verification_time"]
        session_data["report_generated"] = True
        session_data["report_path"] = "kyc_report.json"
        video_kyc_service._write_session(session_id, session_data)
        
        processing_time = time.time() - start_time
        
        # Save DB
        if db:
            repo = VideoKycRepository(db)
            await repo.add_kyc_report({
                "session_id": session_id,
                "status": final_status,
                "report_json": report,
                "verification_time": datetime.utcnow()
            })

        if not overall_pass:
            await audit_service.log_event(session_id, "KYC Decision Failed", status="FAILED", details={"failed_checks": failed_reasons, "processing_time": processing_time}, db=db)
        else:
            await audit_service.log_event(session_id, "KYC Decision Completed", status="SUCCESS", details={"processing_time": processing_time}, db=db)
            
        logger.info(f"KYC Decision Engine -> Status: {final_status} | Reason: {reason} | Time: {processing_time:.2f}s")
        
        return report

kyc_decision_service = KYCDecisionService()
