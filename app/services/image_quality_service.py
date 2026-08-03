import cv2
import numpy as np
import logging

logger = logging.getLogger(__name__)

class ImageQualityService:
    def __init__(self):
        self.blur_threshold = 100.0
        self.min_brightness = 40.0
        self.max_brightness = 215.0
        self.min_resolution = 720

    def check_blur(self, image: np.ndarray) -> tuple[bool, float, str]:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        variance = cv2.Laplacian(gray, cv2.CV_64F).var()
        passed = variance > self.blur_threshold
        msg = "" if passed else "Image is blurry"
        return passed, round(variance, 2), msg

    def check_brightness(self, image: np.ndarray) -> tuple[bool, float, str]:
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        brightness = hsv[..., 2].mean()
        passed = self.min_brightness <= brightness <= self.max_brightness
        
        msg = ""
        if brightness < self.min_brightness:
            msg = "Image is too dark"
        elif brightness > self.max_brightness:
            msg = "Image is too bright"
            
        return passed, round(brightness, 2), msg

    def check_resolution(self, image: np.ndarray) -> tuple[bool, dict, str]:
        h, w = image.shape[:2]
        passed = w >= self.min_resolution and h >= self.min_resolution
        msg = "" if passed else "Resolution too low"
        return passed, {"width": w, "height": h}, msg

    def check_document_visibility(self, image: np.ndarray) -> tuple[bool, str]:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        edges = cv2.Canny(blurred, 50, 150)
        
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if not contours:
            return False, "Document not clearly visible"
            
        largest_contour = max(contours, key=cv2.contourArea)
        area = cv2.contourArea(largest_contour)
        
        image_area = image.shape[0] * image.shape[1]
        
        # A rough heuristic: the largest contiguous edge area should cover at least 5% of the image
        # for a document to be visible.
        if area < (image_area * 0.05):
            return False, "Document is excessively cropped or too small"
            
        return True, ""

    def validate_image(self, image_path: str) -> dict:
        image = cv2.imread(image_path)
        
        if image is None:
            return {
                "passed": False,
                "errors": ["Failed to decode image from path"],
                "blur_score": 0,
                "brightness_score": 0,
                "resolution": {"width": 0, "height": 0}
            }

        errors = []
        
        res_pass, res_info, res_msg = self.check_resolution(image)
        if not res_pass:
            errors.append(res_msg)
            
        blur_pass, blur_score, blur_msg = self.check_blur(image)
        if not blur_pass:
            errors.append(blur_msg)
            
        bright_pass, bright_score, bright_msg = self.check_brightness(image)
        if not bright_pass:
            errors.append(bright_msg)
            
        vis_pass, vis_msg = self.check_document_visibility(image)
        if not vis_pass:
            errors.append(vis_msg)

        passed = len(errors) == 0
        
        logger.info(f"Image Quality Check -> Passed: {passed}, Blur: {blur_score}, Brightness: {bright_score}, Res: {res_info}")

        return {
            "passed": passed,
            "errors": errors,
            "blur_score": blur_score,
            "brightness_score": bright_score,
            "resolution": res_info
        }

image_quality_service = ImageQualityService()
