from pydantic import BaseModel
from typing import Optional
class ImageUploadResponse(BaseModel):
    session_id: str
    prediction: dict
    gradcam_url: Optional[str] = None
    disclaimer: str
    recommendation: str
