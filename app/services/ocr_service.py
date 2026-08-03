import os
import re
import json
import time
import logging
from typing import Dict, Any

try:
    from paddleocr import PaddleOCR
except ImportError:
    PaddleOCR = None

logger = logging.getLogger(__name__)

class OCRService:
    def __init__(self):
        if PaddleOCR:
            self.ocr = PaddleOCR(use_angle_cls=True, lang='en', show_log=False)
        else:
            self.ocr = None
            logger.warning("PaddleOCR not installed.")

    def extract_text(self, image_path: str) -> Dict[str, Any]:
        if not self.ocr:
            return {"success": False, "raw_text": "", "message": "OCR engine unavailable"}
            
        start_time = time.time()
        
        try:
            result = self.ocr.ocr(image_path, cls=True)
            text_lines = []
            confidence_sum = 0
            count = 0
            
            if result and result[0]:
                for line in result[0]:
                    text = line[1][0]
                    conf = line[1][1]
                    text_lines.append(text)
                    confidence_sum += conf
                    count += 1
            
            avg_confidence = (confidence_sum / count) if count > 0 else 0.0
            raw_text = "\n".join(text_lines)
            
            processing_time = time.time() - start_time
            
            return {
                "success": True,
                "raw_text": raw_text,
                "confidence": avg_confidence,
                "processing_time": processing_time
            }
        except Exception as e:
            logger.error(f"OCR Extraction failed: {e}")
            return {"success": False, "raw_text": "", "message": str(e), "processing_time": time.time() - start_time}

    def _clean_text(self, text: str) -> str:
        return re.sub(r'[^A-Za-z0-9\s/:-]', '', text).strip()

    def extract_aadhaar_details(self, image_path: str) -> Dict[str, Any]:
        ocr_result = self.extract_text(image_path)
        if not ocr_result["success"]:
            return ocr_result
            
        raw_text = ocr_result["raw_text"]
        lines = [self._clean_text(line) for line in raw_text.split("\n") if line.strip()]
        
        details = {
            "success": True,
            "document_type": "AADHAAR",
            "name": None,
            "aadhaar_number": None,
            "dob": None,
            "gender": None,
            "raw_text": raw_text,
            "confidence": ocr_result.get("confidence", 0.0),
            "processing_time": ocr_result.get("processing_time", 0.0)
        }
        
        aadhaar_pattern = r'\b\d{4}\s?\d{4}\s?\d{4}\b'
        dob_pattern = r'\b(\d{2}[/-]\d{2}[/-]\d{4})\b'
        year_pattern = r'\b(19|20)\d{2}\b'
        
        for i, line in enumerate(lines):
            if not details["aadhaar_number"]:
                match = re.search(aadhaar_pattern, line)
                if match:
                    details["aadhaar_number"] = match.group().replace(" ", "")
                    
            if not details["dob"]:
                match = re.search(dob_pattern, line)
                if match:
                    details["dob"] = match.group()
                elif "DOB" in line.upper() or "YEAR OF BIRTH" in line.upper() or "YOB" in line.upper():
                    yr_match = re.search(year_pattern, line)
                    if yr_match:
                        details["dob"] = yr_match.group()
                        
            if not details["gender"]:
                if "MALE" in line.upper() and "FEMALE" not in line.upper():
                    details["gender"] = "MALE"
                elif "FEMALE" in line.upper():
                    details["gender"] = "FEMALE"
                elif "TRANSGENDER" in line.upper():
                    details["gender"] = "TRANSGENDER"

        for i, line in enumerate(lines):
            if details["dob"] and details["dob"] in line:
                if i > 0 and not any(char.isdigit() for char in lines[i-1]):
                    details["name"] = lines[i-1]
                break

        return details

    def extract_pan_details(self, image_path: str) -> Dict[str, Any]:
        ocr_result = self.extract_text(image_path)
        if not ocr_result["success"]:
            return ocr_result
            
        raw_text = ocr_result["raw_text"]
        lines = [self._clean_text(line) for line in raw_text.split("\n") if line.strip()]
        
        details = {
            "success": True,
            "document_type": "PAN",
            "name": None,
            "pan_number": None,
            "dob": None,
            "raw_text": raw_text,
            "confidence": ocr_result.get("confidence", 0.0),
            "processing_time": ocr_result.get("processing_time", 0.0)
        }
        
        pan_pattern = r'\b[A-Z]{5}[0-9]{4}[A-Z]{1}\b'
        dob_pattern = r'\b(\d{2}[/-]\d{2}[/-]\d{4})\b'
        
        for i, line in enumerate(lines):
            upper_line = line.upper()
            if not details["pan_number"]:
                match = re.search(pan_pattern, upper_line)
                if match:
                    details["pan_number"] = match.group()
                    
            if not details["dob"]:
                match = re.search(dob_pattern, line)
                if match:
                    details["dob"] = match.group()
                    
        for i, line in enumerate(lines):
            upper_line = line.upper()
            if "INCOME" in upper_line or "TAX" in upper_line or "DEPARTMENT" in upper_line or "GOVT" in upper_line or "INDIA" in upper_line:
                if i + 1 < len(lines) and not any(char.isdigit() for char in lines[i+1]):
                    details["name"] = lines[i+1]
                    break

        return details

ocr_service = OCRService()
