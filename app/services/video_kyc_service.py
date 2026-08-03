import os
import uuid
import json
from datetime import datetime
from fastapi import UploadFile
from app.core.exception_handler import RequestValidationError
from app.services.image_quality_service import image_quality_service
from app.services.face_detection_service import face_detection_service
from app.services.face_matching_service import face_matching_service
from app.services.liveness_service import liveness_service
from app.services.audit_service import audit_service
from app.services.ocr_service import ocr_service
from app.core import config
from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.video_kyc_repository import VideoKycRepository
import logging
import time

logger = logging.getLogger(__name__)

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png"}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB
UPLOAD_DIR = "uploads/video_kyc"

REQUIRED_STEPS = [
    "face",
    "face_with_aadhaar",
    "face_with_pan",
    "aadhaar_front",
    "aadhaar_back",
    "pan_front",
    "liveness_video"
]

ALLOWED_VIDEO_EXTENSIONS = {".mp4", ".webm", ".mov"}

class ImageQualityValidationError(Exception):
    def __init__(self, errors: list):
        self.errors = errors
        super().__init__("Image quality validation failed.")

class FaceDetectionValidationError(Exception):
    pass

class VideoKycService:
    def get_session_file_path(self, session_id: str) -> str:
        return os.path.join(UPLOAD_DIR, session_id, "session.json")

    def _read_session(self, session_id: str) -> dict:
        file_path = self.get_session_file_path(session_id)
        if not os.path.exists(file_path):
            return None
        with open(file_path, "r") as f:
            return json.load(f)

    def _write_session(self, session_id: str, data: dict):
        file_path = self.get_session_file_path(session_id)
        with open(file_path, "w") as f:
            json.dump(data, f, indent=4)

    async def create_session(self, session_id: str = None, db: AsyncSession = None) -> dict:
        if not session_id:
            session_id = str(uuid.uuid4())
        session_dir = os.path.join(UPLOAD_DIR, session_id)
        os.makedirs(session_dir, exist_ok=True)
        session_data = {
            "session_id": session_id,
            "created_at": datetime.utcnow().isoformat(),
            "completed_steps": [],
            "status": "IN_PROGRESS"
        }
        self._write_session(session_id, session_data)
        
        if db:
            repo = VideoKycRepository(db)
            await repo.create_session(session_id)
        
        await audit_service.log_event(session_id, "Session Created", db=db)
        return session_data

    async def update_step(self, session_id: str, step: str, db: AsyncSession = None) -> dict:
        session_data = self._read_session(session_id)
        if not session_data:
            session_data = await self.create_session(session_id, db=db)
            
        if step not in session_data["completed_steps"]:
            session_data["completed_steps"].append(step)
            session_data["current_step"] = step
            
        self._write_session(session_id, session_data)
        
        if db:
            repo = VideoKycRepository(db)
            db_sess = await repo.get_session(session_id)
            if db_sess:
                db_sess.current_step = step
                db_sess.progress = int((len(session_data["completed_steps"]) / len(REQUIRED_STEPS)) * 100) if REQUIRED_STEPS else 0
                await repo.update_session(db_sess)
                
        return session_data

    async def get_status(self, session_id: str, db: AsyncSession = None) -> dict:
        session_data = self._read_session(session_id)
        if not session_data:
            raise ValueError(f"Session {session_id} not found")
            
        completed = session_data["completed_steps"]
        pending = [s for s in REQUIRED_STEPS if s not in completed]
        progress = int((len(completed) / len(REQUIRED_STEPS)) * 100) if REQUIRED_STEPS else 0
        is_completed = len(pending) == 0
        
        current_step = pending[0] if pending else None
        
        return {
            "session_id": session_id,
            "current_step": current_step,
            "completed_steps": completed,
            "pending_steps": pending,
            "progress_percentage": progress,
            "is_completed": is_completed
        }

    async def validate_completion(self, session_id: str, db: AsyncSession = None) -> tuple[bool, list]:
        session_data = self._read_session(session_id)
        if not session_data:
            return False, REQUIRED_STEPS
            
        completed = session_data["completed_steps"]
        pending = [s for s in REQUIRED_STEPS if s not in completed]
        
        if len(pending) == 0:
            session_data["status"] = "COMPLETED"
            self._write_session(session_id, session_data)
            
            if db:
                repo = VideoKycRepository(db)
                db_sess = await repo.get_session(session_id)
                if db_sess:
                    db_sess.status = "COMPLETED"
                    await repo.update_session(db_sess)
                    
            return True, []
            
        return False, pending

    async def process_upload(self, step: str, file: UploadFile, session_id: str = None, db: AsyncSession = None) -> dict:
        ext = os.path.splitext(file.filename)[1].lower()
        
        if step == "liveness_video":
            if ext not in ALLOWED_VIDEO_EXTENSIONS:
                logger.warning(f"Invalid video extension: {ext}")
                raise ValueError("Invalid file type. Only MP4, WEBM, and MOV are allowed for liveness_video.")
        else:
            if ext not in ALLOWED_EXTENSIONS:
                logger.warning(f"Invalid image extension: {ext}")
                raise ValueError("Invalid file type. Only JPG, JPEG, and PNG are allowed.")
            
        contents = await file.read()
        if len(contents) > MAX_FILE_SIZE:
            logger.warning("File size exceeds 5MB limit")
            raise ValueError("File too large. Maximum size is 5 MB.")
            
        if not session_id:
            session_data = await self.create_session(db=db)
            session_id = session_data["session_id"]
        else:
            session_data = self._read_session(session_id)
            if not session_data:
                session_data = await self.create_session(session_id, db=db)
            
        session_dir = os.path.join(UPLOAD_DIR, session_id)
        os.makedirs(session_dir, exist_ok=True)
        
        file_name = f"{step}{ext}"
        file_path = os.path.join(session_dir, file_name)
        
        with open(file_path, "wb") as f:
            f.write(contents)
            
        event_name = "Video Uploaded" if step == "liveness_video" else "Image Uploaded"
        await audit_service.log_event(session_id, event_name, details={"step": step, "file_name": file_name}, db=db)
        
        if db:
            repo = VideoKycRepository(db)
            await repo.add_image({
                "session_id": session_id,
                "step": step,
                "image_path": file_path,
                "crop_path": None
            })
            
        
        if step != "liveness_video":
            validation_result = image_quality_service.validate_image(file_path)
            if not validation_result["passed"]:
                os.remove(file_path)
                await audit_service.log_event(session_id, "Image Quality Validation", status="FAILED", details={"errors": validation_result["errors"]}, db=db)
                raise ImageQualityValidationError(validation_result["errors"])
                
            await audit_service.log_event(session_id, "Image Quality Validation", status="SUCCESS", details={"step": step}, db=db)
                
            if step in ["face", "face_with_aadhaar", "face_with_pan"]:
                crop_name = "face_crop.jpg" if step == "face" else f"{step.split('_with_')[1]}_face.jpg"
                crop_path = os.path.join(session_dir, crop_name)
                
                face_result = face_detection_service.detect_face(file_path, save_crop_path=crop_path)
                if face_result["face_count"] != 1 or face_result["confidence"] < 0.8:
                    os.remove(file_path)
                    if os.path.exists(crop_path):
                        os.remove(crop_path)
                    await audit_service.log_event(session_id, "Face Detection", status="FAILED", details={"face_count": face_result["face_count"]}, db=db)
                    raise FaceDetectionValidationError("Exactly one clear face is required.")
                await audit_service.log_event(session_id, "Face Detection", status="SUCCESS", details={"step": step, "confidence": face_result["confidence"], "crop": crop_name}, db=db)
                
            if step in ["aadhaar_front", "pan_front"]:
                await audit_service.log_event(session_id, "OCR Started", details={"step": step}, db=db)
                if step == "aadhaar_front":
                    ocr_res = ocr_service.extract_aadhaar_details(file_path)
                    json_name = "aadhaar_ocr.json"
                    doc_key = "aadhaar"
                else:
                    ocr_res = ocr_service.extract_pan_details(file_path)
                    json_name = "pan_ocr.json"
                    doc_key = "pan"
                    
                if not ocr_res.get("success", False):
                    await audit_service.log_event(session_id, "OCR Failed", status="FAILED", details={"step": step, "message": ocr_res.get("message")}, db=db)
                    logger.error(f"OCR failed for {step}")
                else:
                    # Save OCR JSON
                    ocr_json_path = os.path.join(session_dir, json_name)
                    with open(ocr_json_path, "w") as f:
                        json.dump(ocr_res, f, indent=4)
                        
                    if db:
                        repo = VideoKycRepository(db)
                        await repo.add_ocr_result({
                            "session_id": session_id,
                            "document_type": ocr_res.get("document_type"),
                            "name": ocr_res.get("name"),
                            "document_number": ocr_res.get("aadhaar_number") or ocr_res.get("pan_number"),
                            "dob": ocr_res.get("dob"),
                            "gender": ocr_res.get("gender"),
                            "raw_text": ocr_res.get("raw_text"),
                            "raw_json": ocr_res
                        })
                        
                    # Audit and Log
                    await audit_service.log_event(
                        session_id, 
                        "OCR Completed", 
                        status="SUCCESS", 
                        details={
                            "document_type": ocr_res.get("document_type"),
                            "confidence": ocr_res.get("confidence"),
                            "processing_time": ocr_res.get("processing_time")
                        },
                        db=db
                    )
                    logger.info(f"OCR Completed for {step} | Type: {ocr_res.get('document_type')} | Confidence: {ocr_res.get('confidence')} | Time: {ocr_res.get('processing_time')}s")
                    
                    # Update session.json
                    session_data = self._read_session(session_id)
                    session_data["ocr_completed"] = True
                    if "documents" not in session_data:
                        session_data["documents"] = {}
                    session_data["documents"][doc_key] = json_name
                    self._write_session(session_id, session_data)
            
        await self.update_step(session_id, step, db=db)
            
        logger.info(f"Saved {step} image for session {session_id} at {file_path}")
        
        return {
            "session_id": session_id,
            "step": step,
            "file_name": file_name
        }

    async def submit_kyc(self, session_id: str, db: AsyncSession = None) -> dict:
        is_completed, missing_steps = await self.validate_completion(session_id, db=db)
        if not is_completed:
            return {
                "success": False,
                "message": "Video KYC is incomplete.",
                "missing_steps": missing_steps
            }
            
        session_dir = os.path.join(UPLOAD_DIR, session_id)
        
        def get_file(step_name, is_video=False):
            extensions = ALLOWED_VIDEO_EXTENSIONS if is_video else ALLOWED_EXTENSIONS
            for ext in extensions:
                path = os.path.join(session_dir, f"{step_name}{ext}")
                if os.path.exists(path):
                    return path
            return None
            
        face_path = get_file("face")
        face_aadhaar_path = get_file("face_with_aadhaar")
        face_pan_path = get_file("face_with_pan")
        liveness_video_path = get_file("liveness_video", is_video=True)
        
        # 2 & 3: Run image quality & face detection for required face images
        for path in [face_path, face_aadhaar_path, face_pan_path]:
            validation_result = image_quality_service.validate_image(path)
            if not validation_result["passed"]:
                raise ImageQualityValidationError(validation_result["errors"])
                
            face_result = face_detection_service.detect_face(path)
            if face_result["face_count"] != 1 or face_result["confidence"] < 0.8:
                raise FaceDetectionValidationError("Exactly one clear face is required.")
                
        # 4: Run face matching
        await audit_service.log_event(session_id, "Face Matching Started", db=db)
        start_time = time.time()
        
        # Use crop paths if they exist, fallback to original paths if not
        face_crop = os.path.join(session_dir, "face_crop.jpg")
        aadhaar_crop = os.path.join(session_dir, "aadhaar_face.jpg")
        pan_crop = os.path.join(session_dir, "pan_face.jpg")
        
        img1 = face_crop if os.path.exists(face_crop) else face_path
        img2_aadhaar = aadhaar_crop if os.path.exists(aadhaar_crop) else face_aadhaar_path
        img2_pan = pan_crop if os.path.exists(pan_crop) else face_pan_path
        
        try:
            aadhaar_sim = face_matching_service.compare_faces(img1, img2_aadhaar)
            pan_sim = face_matching_service.compare_faces(img1, img2_pan)
        except Exception as e:
            await audit_service.log_event(session_id, "Face Matching Failed", status="FAILED", details={"error": str(e)}, db=db)
            raise ValueError(f"Face Matching error: {e}")
            
        processing_time = time.time() - start_time
        overall_sim = (aadhaar_sim + pan_sim) / 2.0
        
        required_threshold = config.FACE_MATCH_THRESHOLD * 100
        passed = aadhaar_sim >= required_threshold and pan_sim >= required_threshold
        
        details = {
            "face_to_aadhaar_similarity": round(aadhaar_sim, 2),
            "face_to_pan_similarity": round(pan_sim, 2),
            "overall_similarity": round(overall_sim, 2),
            "required_threshold": required_threshold
        }
        
        match_result = {
            "aadhaar_similarity": round(aadhaar_sim, 2),
            "pan_similarity": round(pan_sim, 2),
            "threshold": required_threshold,
            "status": "PASS" if passed else "FAIL"
        }
        
        with open(os.path.join(session_dir, "face_match.json"), "w") as f:
            json.dump(match_result, f, indent=4)
            
        if db:
            repo = VideoKycRepository(db)
            await repo.add_face_match({
                "session_id": session_id,
                "aadhaar_similarity": aadhaar_sim,
                "pan_similarity": pan_sim,
                "overall_similarity": overall_sim,
                "threshold": required_threshold,
                "status": "PASS" if passed else "FAIL"
            })
            
        audit_details = {
            "aadhaar_similarity": round(aadhaar_sim, 2),
            "pan_similarity": round(pan_sim, 2),
            "overall_similarity": round(overall_sim, 2),
            "processing_time": processing_time
        }
        
        logger.info(f"Face Matching Completed | Aadhaar: {aadhaar_sim:.2f} | PAN: {pan_sim:.2f} | Overall: {overall_sim:.2f} | Time: {processing_time:.2f}s")
        
        if not passed:
            await audit_service.log_event(session_id, "Face Matching Failed", status="FAILED", details=audit_details, db=db)
            return {
                "success": False,
                "message": "Face verification failed.",
                "details": details
            }
        
        await audit_service.log_event(session_id, "Face Matching Completed", status="SUCCESS", details=audit_details, db=db)
            
        # 5: Liveness Detection
        liveness_result = liveness_service.verify_liveness(liveness_video_path)
        liveness_details = {
            "score": liveness_result["liveness_score"],
            "passed": liveness_result["success"],
            "blink_detected": liveness_result["blink_detected"],
            "head_left": liveness_result["head_left"],
            "head_right": liveness_result["head_right"],
            "face_present": liveness_result["face_present"]
        }
        details["liveness"] = liveness_details
        
        if db:
            repo = VideoKycRepository(db)
            await repo.add_liveness({
                "session_id": session_id,
                "blink_detected": liveness_result["blink_detected"],
                "head_left": liveness_result["head_left"],
                "head_right": liveness_result["head_right"],
                "face_present": liveness_result["face_present"],
                "liveness_score": liveness_result["liveness_score"],
                "status": "PASS" if liveness_result["success"] else "FAIL"
            })
            
        if not liveness_result["success"]:
            await audit_service.log_event(session_id, "Liveness Detection", status="FAILED", details=liveness_details, db=db)
            return {
                "success": False,
                "message": "Liveness verification failed.",
                "details": details
            }
        await audit_service.log_event(session_id, "Liveness Detection", status="SUCCESS", details=liveness_details, db=db)
            
        await audit_service.log_event(session_id, "KYC Submitted", db=db)
            
        # 6: Mark VERIFIED and update session.json
        session_data = self._read_session(session_id)
        session_data["status"] = "VERIFIED"
        session_data["verification_time"] = datetime.utcnow().isoformat()
        session_data["face_matching_completed"] = True
        session_data["face_match_result"] = "face_match.json"
        
        # Backward compatibility for other modules looking for face_match obj
        session_data["face_match"] = {
            "aadhaar_similarity": round(aadhaar_sim, 2),
            "pan_similarity": round(pan_sim, 2)
        }
        session_data["liveness"] = details["liveness"]
        # Save session so Decision Engine can read the latest data
        self._write_session(session_id, session_data)
        
        if db:
            repo = VideoKycRepository(db)
            db_sess = await repo.get_session(session_id)
            if db_sess:
                db_sess.status = "VERIFIED"
                await repo.update_session(db_sess)
        
        logger.info(f"Session {session_id} AI checks complete. Similarity: Aadhaar={aadhaar_sim:.2f}, PAN={pan_sim:.2f}. Liveness={liveness_result['liveness_score']:.2f}")
        
        # 7. Final Decision Engine
        from app.services.kyc_decision_service import kyc_decision_service
        try:
            report = await kyc_decision_service.generate_final_report(session_id, db=db)
            final_status = report.get("status")
        except Exception as e:
            logger.error(f"Decision Engine failed: {e}")
            final_status = "ERROR"
            
        return {
            "success": final_status == "PASS",
            "message": "Video KYC verification completed.",
            "details": details,
            "final_status": final_status
        }

video_kyc_service = VideoKycService()
