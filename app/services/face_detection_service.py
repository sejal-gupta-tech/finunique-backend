import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import time
import logging
import os
from typing import Dict, Any

logger = logging.getLogger(__name__)

class FaceDetectionService:
    def __init__(self):
        model_path = os.path.join(os.path.dirname(__file__), "..", "..", "blaze_face_short_range.tflite")
        model_path = os.path.abspath(model_path)
        
        base_options = python.BaseOptions(model_asset_path=model_path)
        options = vision.FaceDetectorOptions(base_options=base_options, min_detection_confidence=0.5)
        self.detector = vision.FaceDetector.create_from_options(options)

    def detect_face(self, image_path: str, save_crop_path: str = None) -> Dict[str, Any]:
        start_time = time.time()
        
        try:
            # Load the input image
            mp_image = mp.Image.create_from_file(image_path)
        except Exception as e:
            logger.error(f"Failed to load image for face detection: {e}")
            return {
                "face_detected": False,
                "face_count": 0,
                "bounding_box": None,
                "confidence": 0.0
            }
        
        detection_result = self.detector.detect(mp_image)
        
        detection_time = time.time() - start_time
        
        face_count = 0
        best_face = None
        best_confidence = 0.0
        
        if detection_result.detections:
            face_count = len(detection_result.detections)
            for detection in detection_result.detections:
                # Get the highest confidence score from categories
                confidence = detection.categories[0].score if detection.categories else 0.0
                if confidence > best_confidence:
                    best_confidence = confidence
                    
                    bbox = detection.bounding_box
                    best_face = {
                        "x": max(0, bbox.origin_x),
                        "y": max(0, bbox.origin_y),
                        "width": bbox.width,
                        "height": bbox.height
                    }

        if best_face and save_crop_path:
            try:
                img = cv2.imread(image_path)
                if img is not None:
                    x = best_face["x"]
                    y = best_face["y"]
                    w = best_face["width"]
                    h = best_face["height"]
                    
                    # Ensure within bounds
                    ih, iw = img.shape[:2]
                    x1, y1 = max(0, x), max(0, y)
                    x2, y2 = min(iw, x + w), min(ih, y + h)
                    
                    if x2 > x1 and y2 > y1:
                        crop_img = img[y1:y2, x1:x2]
                        cv2.imwrite(save_crop_path, crop_img)
                        logger.info(f"Saved face crop to {save_crop_path}")
            except Exception as e:
                logger.error(f"Failed to crop and save face: {e}")

        logger.info(f"Face Detection -> Count: {face_count}, Best Confidence: {best_confidence:.2f}, Time: {detection_time:.3f}s")
                    
        return {
            "face_detected": face_count > 0,
            "face_count": face_count,
            "bounding_box": best_face,
            "confidence": best_confidence
        }

face_detection_service = FaceDetectionService()
