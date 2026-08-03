import cv2
# pyrefly: ignore [missing-import]
import mediapipe as mp
# pyrefly: ignore [missing-import]
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import math
import logging
import time
import os
from app.core import config

logger = logging.getLogger(__name__)

class LivenessService:
    def __init__(self):
        model_path = os.path.join(os.path.dirname(__file__), "..", "..", "face_landmarker.task")
        model_path = os.path.abspath(model_path)
        
        base_options = python.BaseOptions(model_asset_path=model_path)
        options = vision.FaceLandmarkerOptions(
            base_options=base_options,
            running_mode=vision.RunningMode.VIDEO,
            num_faces=1,
            min_face_detection_confidence=0.5,
            min_face_presence_confidence=0.5,
            min_tracking_confidence=0.5
        )
        self.landmarker = vision.FaceLandmarker.create_from_options(options)
        
        # EAR thresholds
        self.EAR_THRESHOLD = 0.21

    def _calculate_ear(self, landmarks, left_indices, right_indices):
        def distance(p1, p2):
            return math.hypot(p1.x - p2.x, p1.y - p2.y)
        
        def eye_aspect_ratio(eye_indices):
            try:
                p1 = landmarks[eye_indices[0]]
                p2 = landmarks[eye_indices[1]]
                p3 = landmarks[eye_indices[2]]
                p4 = landmarks[eye_indices[3]]
                p5 = landmarks[eye_indices[4]]
                p6 = landmarks[eye_indices[5]]
                
                v1 = distance(p2, p6)
                v2 = distance(p3, p5)
                h = distance(p1, p4)
                
                if h == 0:
                    return 0
                return (v1 + v2) / (2.0 * h)
            except IndexError:
                return 0.3

        # MediaPipe face mesh eye landmarks
        left_ear = eye_aspect_ratio([33, 160, 158, 133, 153, 144])
        right_ear = eye_aspect_ratio([362, 385, 387, 263, 373, 380])
        
        return (left_ear + right_ear) / 2.0

    def verify_liveness(self, video_path: str) -> dict:
        if not video_path:
            return {
                "success": False,
                "blink_detected": False,
                "head_left": False,
                "head_right": False,
                "face_present": False,
                "liveness_score": 0.0
            }

        start_time = time.time()
        cap = cv2.VideoCapture(video_path)
        
        total_frames = 0
        frames_with_face = 0
        blink_count = 0
        
        head_turned_left = False
        head_turned_right = False
        
        is_eyes_closed = False
        
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
                
            total_frames += 1
            # Skip frames to speed up processing
            if total_frames % 2 != 0:
                continue
                
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame_rgb)
            
            # MediaPipe tasks require strictly increasing timestamps
            timestamp_ms = int(cap.get(cv2.CAP_PROP_POS_MSEC))
            if timestamp_ms <= 0:
                timestamp_ms = total_frames * 33 # Fallback approximation
                
            try:
                results = self.landmarker.detect_for_video(mp_image, timestamp_ms)
            except Exception as e:
                logger.error(f"Landmarker error at frame {total_frames}: {e}")
                continue
            
            if results.face_landmarks:
                if len(results.face_landmarks) > 1:
                    cap.release()
                    return {
                        "success": False,
                        "blink_detected": False,
                        "head_left": False,
                        "head_right": False,
                        "face_present": False,
                        "liveness_score": 0.0,
                        "message": "Multiple faces detected."
                    }
                    
                frames_with_face += 1
                landmarks = results.face_landmarks[0]
                
                # 1. Blink Detection
                ear = self._calculate_ear(landmarks, [], [])
                if ear < self.EAR_THRESHOLD:
                    if not is_eyes_closed:
                        is_eyes_closed = True
                        blink_count += 1
                else:
                    is_eyes_closed = False
                    
                # 2. Head turn detection
                nose = landmarks[1]
                left_cheek = landmarks[234]
                right_cheek = landmarks[454]
                
                dist_left = nose.x - left_cheek.x
                dist_right = right_cheek.x - nose.x
                
                if dist_right > 0 and (dist_left / dist_right) > 2.0:
                    head_turned_right = True
                elif dist_left > 0 and (dist_right / dist_left) > 2.0:
                    head_turned_left = True
                    
        cap.release()
        
        processing_time = time.time() - start_time
        
        if total_frames == 0:
            return {
                "success": False,
                "blink_detected": False,
                "head_left": False,
                "head_right": False,
                "face_present": False,
                "liveness_score": 0.0
            }
            
        # Face must be present in at least 80% of analyzed frames
        # Since we skip every other frame, frames_with_face is compared against total_frames // 2
        analyzed_frames = total_frames // 2
        if analyzed_frames == 0:
            analyzed_frames = 1
            
        face_present_ratio = (frames_with_face / analyzed_frames)
        face_present = face_present_ratio >= 0.8
        
        has_blink = blink_count > 0
        
        score = 0.0
        if face_present:
            score += 0.4
        if has_blink:
            score += 0.2
        if head_turned_left:
            score += 0.2
        if head_turned_right:
            score += 0.2
            
        passed = score >= config.LIVENESS_THRESHOLD and face_present and has_blink
        
        logger.info(f"Liveness Check -> Score: {score:.2f}, Blinks: {blink_count}, Left: {head_turned_left}, Right: {head_turned_right}. Time: {processing_time:.2f}s")
        
        return {
            "success": passed,
            "blink_detected": has_blink,
            "head_left": head_turned_left,
            "head_right": head_turned_right,
            "face_present": face_present,
            "liveness_score": round(score, 2)
        }

liveness_service = LivenessService()
