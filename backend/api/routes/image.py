"""
Image analysis API routes.

Why this file exists:
    Receives skin images, runs EfficientNet classification + Grad-CAM,
    returns prediction with visual explanation.

Input: POST /image with image file
Output: Image classification + Grad-CAM overlay URL
"""
from fastapi import APIRouter, UploadFile, File
from backend.services.image_service import ImageService

router = APIRouter()
image_service = ImageService()

@router.post("/image")
async def analyze_image(image: UploadFile = File(...)):
    """Upload skin image and get AI-assisted classification."""
    result = await image_service.classify(image)
    return result
