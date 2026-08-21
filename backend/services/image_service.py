from backend.inference.image_classifier import ImageClassifier
class ImageService:
    def __init__(self):
        self.classifier = ImageClassifier()
    async def classify(self, image):
        content = await image.read()
        return self.classifier.classify(content)
