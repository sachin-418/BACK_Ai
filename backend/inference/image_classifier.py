from typing import Dict
class ImageClassifier:
    def classify(self, image_bytes: bytes) -> Dict:
        return {"class": "Melanocytic nevi", "probability": 0.65, "confidence": "moderate"}
