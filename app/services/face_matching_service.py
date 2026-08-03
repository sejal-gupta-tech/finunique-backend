import cv2
import numpy as np
import logging
import time
from numpy.linalg import norm
from insightface.app import FaceAnalysis

logger = logging.getLogger(__name__)

class FaceMatchingService:
    def __init__(self):
        # We use the standard buffalo_l model which comes with insightface
        self.app = FaceAnalysis(name='buffalo_l')
        # Prepare the model (ctx_id=0 for CPU fallback or GPU if available)
        self.app.prepare(ctx_id=0, det_size=(640, 640))

    def extract_embedding(self, image_path: str) -> np.ndarray:
        start_time = time.time()
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"Failed to load image at {image_path}")
            
        faces = self.app.get(image)
        if not faces:
            raise ValueError(f"No face found in {image_path}")
            
        extraction_time = time.time() - start_time
        logger.info(f"Face Embedding Extraction -> Time: {extraction_time:.3f}s for {image_path}")
        
        # Returning the embedding of the first face found
        return faces[0].embedding

    def calculate_similarity(self, embedding1: np.ndarray, embedding2: np.ndarray) -> float:
        similarity = np.dot(embedding1, embedding2) / (norm(embedding1) * norm(embedding2))
        return float(similarity * 100)

    def compare_faces(self, image1_path: str, image2_path: str) -> float:
        emb1 = self.extract_embedding(image1_path)
        emb2 = self.extract_embedding(image2_path)
        return self.calculate_similarity(emb1, emb2)

face_matching_service = FaceMatchingService()
