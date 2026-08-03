import os

# We can add more config variables here in the future
FACE_MATCH_THRESHOLD = float(os.getenv("FACE_MATCH_THRESHOLD", "0.60"))
LIVENESS_THRESHOLD = float(os.getenv("LIVENESS_THRESHOLD", "0.80"))
